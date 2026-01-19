-- Script to clear all tickets, comments, and todos from database
-- WARNING: This will delete ALL data from these tables!

-- Delete in correct order (child records first due to foreign keys)

-- Delete todo-related records first
DELETE FROM todo_assignments;
DELETE FROM todo_tags;
DELETE FROM todo_attachments;
DELETE FROM todo_list_items;
DELETE FROM todo_comments;
DELETE FROM todos;

-- Delete comments (they reference tickets)
DELETE FROM comments;

-- Delete tickets
DELETE FROM tickets;

-- Verify deletion (uncomment to check)
-- SELECT COUNT(*) as ticket_count FROM tickets;
-- SELECT COUNT(*) as comment_count FROM comments;
-- SELECT COUNT(*) as todo_count FROM todos;



