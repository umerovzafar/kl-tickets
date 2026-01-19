"""Todos API router"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from app.application.dto.todo_dto import (
    TodoCreateDTO,
    TodoUpdateDTO,
    TodoResponseDTO,
    TodoCommentCreateDTO,
    TodoCommentResponseDTO,
    TodoListItemCreateDTO,
    TodoListItemUpdateDTO,
    TodoListItemResponseDTO,
    TodoColumnCreateDTO,
    TodoColumnUpdateDTO,
    TodoColumnResponseDTO,
    TodoColumnsUpdateDTO,
)
from app.presentation.api.v1.dependencies import (
    get_todo_use_cases,
    get_current_active_user,
    get_admin_or_it_user,
    get_todo_column_repository,
)
from app.application.use_cases.todo_use_cases import TodoUseCases
from app.infrastructure.websocket import manager

router = APIRouter(prefix="/todos", tags=["todos"], redirect_slashes=False)


@router.post("/", response_model=TodoResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_data: TodoCreateDTO,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Create a new todo
    
    Any authenticated user can create a todo.
    """
    try:
        todo = await use_cases.create_todo(todo_data, current_user["id"])
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_created event to all users
        event = {
            "type": "todo_created",
            "todo": todo_dict,
        }
        await manager.broadcast_to_all(event)
        print(f"✅ Todo creation broadcast completed for todo {todo_dict.get('id')}")
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/", response_model=List[TodoResponseDTO])
async def get_all_todos(
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Get all todos
    
    - Admin and IT: see all todos
    - User: see only their own todos (created by or assigned to)
    """
    user_role = current_user.get("role")
    if user_role in ["admin", "it"]:
        return await use_cases.get_all_todos()
    else:
        return await use_cases.get_user_todos(current_user["id"])


@router.get("/my", response_model=List[TodoResponseDTO])
async def get_my_todos(
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Get current user's todos"""
    return await use_cases.get_user_todos(current_user["id"])


@router.get("/status/{status}", response_model=List[TodoResponseDTO])
async def get_todos_by_status(
    status: str,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Get todos by status"""
    user_role = current_user.get("role")
    if user_role in ["admin", "it"]:
        return await use_cases.get_todos_by_status(status)
    else:
        # For regular users, filter by status and user
        all_user_todos = await use_cases.get_user_todos(current_user["id"])
        return [todo for todo in all_user_todos if todo.status == status]


@router.get("/{todo_id}", response_model=TodoResponseDTO)
async def get_todo(
    todo_id: str,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Get todo by ID
    
    - Admin and IT: can see any todo
    - User: can only see their own todos (created by or assigned to)
    """
    todo = await use_cases.get_todo(todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    # Check permissions
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if todo.created_by != current_user["id"] and current_user["id"] not in todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to view this todo",
            )
    
    return todo


@router.put("/{todo_id}", response_model=TodoResponseDTO)
async def update_todo(
    todo_id: str,
    todo_data: TodoUpdateDTO,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Update todo
    
    - Admin and IT: can update any todo
    - User: can only update their own todos (created by or assigned to)
    """
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to update this todo",
            )
    
    try:
        todo = await use_cases.update_todo(todo_id, todo_data)
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_updated event to all users
        event = {
            "type": "todo_updated",
            "todo": todo_dict,
        }
        await manager.broadcast_to_all(event)
        print(f"✅ Todo update broadcast completed for todo {todo_id}")
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: str,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Delete todo permanently
    
    - Admin and IT: can delete any todo
    - User: can only delete their own todos (created by)
    """
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to delete this todo",
            )
    
    deleted = await use_cases.delete_todo(todo_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    # Broadcast todo_deleted event to all users
    event = {
        "type": "todo_deleted",
        "todo_id": todo_id,
    }
    await manager.broadcast_to_all(event)
    print(f"✅ Todo deletion broadcast completed for todo {todo_id}")


@router.post("/{todo_id}/archive", response_model=TodoResponseDTO)
async def archive_todo(
    todo_id: str,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Archive todo (set status to archived)"""
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to archive this todo",
            )
    
    try:
        todo = await use_cases.archive_todo(todo_id)
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_updated event (archived is an update)
        event = {
            "type": "todo_updated",
            "todo": todo_dict,
        }
        await manager.broadcast_to_all(event)
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/{todo_id}/restore", response_model=TodoResponseDTO)
async def restore_todo(
    todo_id: str,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Restore todo from archive"""
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to restore this todo",
            )
    
    try:
        todo = await use_cases.restore_todo(todo_id)
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_updated event (restored is an update)
        event = {
            "type": "todo_updated",
            "todo": todo_dict,
        }
        await manager.broadcast_to_all(event)
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/{todo_id}/comments", response_model=TodoResponseDTO)
async def add_comment(
    todo_id: str,
    comment_data: TodoCommentCreateDTO,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Add comment to todo"""
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to comment on this todo",
            )
    
    try:
        todo = await use_cases.add_comment(todo_id, comment_data, current_user["id"])
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_comment_added event
        event = {
            "type": "todo_comment_added",
            "todo": todo_dict,
            "todo_id": todo_id,
        }
        await manager.broadcast_to_all(event)
        print(f"✅ Todo comment broadcast completed for todo {todo_id}")
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/{todo_id}/todo-list-items", response_model=TodoResponseDTO)
async def add_todo_list_item(
    todo_id: str,
    item_data: TodoListItemCreateDTO,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Add item to todo list (checklist)"""
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to modify this todo",
            )
    
    try:
        todo = await use_cases.add_todo_list_item(todo_id, item_data)
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_list_item_added event
        event = {
            "type": "todo_list_item_added",
            "todo": todo_dict,
            "todo_id": todo_id,
        }
        await manager.broadcast_to_all(event)
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/{todo_id}/todo-list-items/{item_id}", response_model=TodoResponseDTO)
async def update_todo_list_item(
    todo_id: str,
    item_id: str,
    item_data: TodoListItemUpdateDTO,  # Accept JSON body with checked field
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Update todo list item (checklist item)"""
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to modify this todo",
            )
    
    try:
        # Use checked from DTO
        checked = item_data.checked
        todo = await use_cases.update_todo_list_item(todo_id, item_id, checked)
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_list_item_updated event
        event = {
            "type": "todo_list_item_updated",
            "todo": todo_dict,
            "todo_id": todo_id,
            "item_id": item_id,
        }
        await manager.broadcast_to_all(event)
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{todo_id}/todo-list-items/{item_id}", response_model=TodoResponseDTO)
async def delete_todo_list_item(
    todo_id: str,
    item_id: str,
    use_cases: TodoUseCases = Depends(get_todo_use_cases),
    current_user: dict = Depends(get_current_active_user),
):
    """Delete todo list item (checklist item)"""
    # Check permissions
    existing_todo = await use_cases.get_todo(todo_id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID '{todo_id}' not found",
        )
    
    user_role = current_user.get("role")
    if user_role not in ["admin", "it"]:
        if existing_todo.created_by != current_user["id"] and current_user["id"] not in existing_todo.assigned_to:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to modify this todo",
            )
    
    try:
        todo = await use_cases.delete_todo_list_item(todo_id, item_id)
        
        # Convert todo to dict for WebSocket
        if hasattr(todo, 'model_dump'):
            todo_dict = todo.model_dump(mode='json')
        elif hasattr(todo, 'dict'):
            todo_dict = todo.dict()
        else:
            todo_dict = todo
        
        # Broadcast todo_list_item_deleted event
        event = {
            "type": "todo_list_item_deleted",
            "todo": todo_dict,
            "todo_id": todo_id,
            "item_id": item_id,
        }
        await manager.broadcast_to_all(event)
        
        return todo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

