-- Migration script to add estimated_time column to tickets table
-- Run this SQL command in your PostgreSQL database

-- Check if column exists and add it if not
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_name = 'tickets' 
        AND column_name = 'estimated_time'
    ) THEN
        ALTER TABLE tickets ADD COLUMN estimated_time VARCHAR(100);
        RAISE NOTICE 'Column estimated_time added successfully';
    ELSE
        RAISE NOTICE 'Column estimated_time already exists';
    END IF;
END $$;



