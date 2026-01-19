"""Add column endpoints to todos.py"""
import sys

endpoints_code = """

# ========== Todo Columns Endpoints ==========

@router.get("/columns", response_model=List[TodoColumnResponseDTO])
async def get_todo_columns(
    column_repo = Depends(get_todo_column_repository),
    current_user: dict = Depends(get_current_active_user),
):
    \"\"\"Get all todo board columns\"\"\"
    columns = await column_repo.get_all()
    return columns


@router.post("/columns", response_model=List[TodoColumnResponseDTO])
async def update_todo_columns(
    columns_data: TodoColumnsUpdateDTO,
    column_repo = Depends(get_todo_column_repository),
    current_user: dict = Depends(get_current_active_user),
):
    \"\"\"Update all todo board columns (replace all)\"\"\"
    # Convert DTOs to dicts
    columns_dict = [
        {
            "column_id": col.column_id,
            "title": col.title,
            "status": col.status,
            "color": col.color,
            "background_image": col.background_image,
            "order_index": col.order_index,
        }
        for col in columns_data.columns
    ]
    
    # Bulk create (replaces all)
    columns = await column_repo.bulk_create(columns_dict)
    
    # Convert to response DTOs
    columns_response = [
        TodoColumnResponseDTO(
            id=str(col.id),
            column_id=col.column_id,
            title=col.title,
            status=col.status,
            color=col.color,
            background_image=col.background_image,
            order_index=col.order_index,
            created_at=col.created_at,
            updated_at=col.updated_at,
        )
        for col in columns
    ]
    
    # Broadcast columns update to all users
    await manager.broadcast_to_all({
        "type": "columns_updated",
        "columns": [
            {
                "id": col.column_id,
                "title": col.title,
                "status": col.status,
                "color": col.color,
                "backgroundImage": col.background_image,
            }
            for col in columns_response
        ]
    })
    
    print(f"✅ Updated {len(columns_response)} columns and broadcasted to all users")
    
    return columns_response
"""

try:
    # Read current file
    with open('app/presentation/api/v1/routers/todos.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if endpoints already exist
    if '@router.get("/columns"' in content:
        print("✅ Column endpoints already exist")
        sys.exit(0)
    
    # Append endpoints
    with open('app/presentation/api/v1/routers/todos.py', 'a', encoding='utf-8') as f:
        f.write(endpoints_code)
    
    print("✅ Successfully added column endpoints")
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)



