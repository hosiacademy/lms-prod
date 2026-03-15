#!/usr/bin/env python3
"""Implement comprehensive admin chat system with country-based relationships"""

import subprocess

SQL_COMMANDS = """
-- ============================================================================
-- ADMIN CHAT SYSTEM IMPLEMENTATION
-- Enables: HR Admin ↔ Executive ↔ Sales/Marketing Admin direct country-linked chats
-- ============================================================================

-- 1. Add executive admin type to administrators table
ALTER TABLE administrators ADD COLUMN IF NOT EXISTS is_executive_admin BOOLEAN DEFAULT FALSE;
ALTER TABLE administrators ADD COLUMN IF NOT EXISTS is_sales_admin BOOLEAN DEFAULT FALSE;
ALTER TABLE administrators ADD COLUMN IF NOT EXISTS is_marketing_admin BOOLEAN DEFAULT FALSE;

-- 2. Create executive_country_assignments table for executive country coverage
CREATE TABLE IF NOT EXISTS executive_country_assignments (
    id BIGSERIAL PRIMARY KEY,
    executive_admin_id BIGINT NOT NULL REFERENCES administrators(id) ON DELETE CASCADE,
    country_id BIGINT NOT NULL REFERENCES localization_countries(id),
    region_level VARCHAR(50) DEFAULT 'country',
    assignment_type VARCHAR(50) DEFAULT 'executive_coverage',
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    assigned_by_id BIGINT REFERENCES users(id),
    is_active BOOLEAN DEFAULT TRUE,
    coverage_area TEXT,
    responsibilities JSONB DEFAULT '[]'::JSONB,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(executive_admin_id, country_id)
);

-- 3. Create sales_marketing_country_assignments table for sales/marketing admins
CREATE TABLE IF NOT EXISTS sales_marketing_country_assignments (
    id BIGSERIAL PRIMARY KEY,
    sales_marketing_admin_id BIGINT NOT NULL REFERENCES administrators(id) ON DELETE CASCADE,
    country_id BIGINT NOT NULL REFERENCES localization_countries(id),
    admin_type VARCHAR(50) CHECK (admin_type IN ('sales', 'marketing', 'both')),
    assignment_type VARCHAR(50) DEFAULT 'sales_coverage',
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    assigned_by_id BIGINT REFERENCES users(id),
    is_active BOOLEAN DEFAULT TRUE,
    sales_target DECIMAL(12,2),
    marketing_budget DECIMAL(12,2),
    performance_metrics JSONB DEFAULT '{}'::JSONB,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(sales_marketing_admin_id, country_id)
);

-- 4. Create admin_chat_relationships table to track chat permissions
CREATE TABLE IF NOT EXISTS admin_chat_relationships (
    id BIGSERIAL PRIMARY KEY,
    admin1_id BIGINT NOT NULL REFERENCES administrators(id) ON DELETE CASCADE,
    admin2_id BIGINT NOT NULL REFERENCES administrators(id) ON DELETE CASCADE,
    relationship_type VARCHAR(50) DEFAULT 'country_linked',
    country_id BIGINT REFERENCES localization_countries(id),
    can_chat_directly BOOLEAN DEFAULT TRUE,
    chat_permissions JSONB DEFAULT '{
        "can_initiate": true,
        "can_send_files": true,
        "can_send_voice": true,
        "can_archive": true
    }'::JSONB,
    chat_room_id VARCHAR(100) REFERENCES communication_chatroom(id),
    last_chat_at TIMESTAMP WITH TIME ZONE,
    chat_count INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(admin1_id, admin2_id, country_id)
);

-- 5. Create system_admin_chat_access table for direct chats with system admin
CREATE TABLE IF NOT EXISTS system_admin_chat_access (
    id BIGSERIAL PRIMARY KEY,
    admin_id BIGINT NOT NULL REFERENCES administrators(id) ON DELETE CASCADE,
    system_admin_id BIGINT NOT NULL REFERENCES administrators(id) ON DELETE CASCADE,
    chat_room_id VARCHAR(100) REFERENCES communication_chatroom(id),
    issue_category VARCHAR(100),
    issue_priority VARCHAR(20) DEFAULT 'normal',
    issue_description TEXT,
    last_report_at TIMESTAMP WITH TIME ZONE,
    report_count INTEGER DEFAULT 0,
    resolution_status VARCHAR(50) DEFAULT 'open',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(admin_id, system_admin_id)
);

-- 6. Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_executive_country_assignments_exec ON executive_country_assignments(executive_admin_id, is_active);
CREATE INDEX IF NOT EXISTS idx_executive_country_assignments_country ON executive_country_assignments(country_id, is_active);
CREATE INDEX IF NOT EXISTS idx_sales_marketing_country_assignments_admin ON sales_marketing_country_assignments(sales_marketing_admin_id, is_active);
CREATE INDEX IF NOT EXISTS idx_sales_marketing_country_assignments_country ON sales_marketing_country_assignments(country_id, is_active);
CREATE INDEX IF NOT EXISTS idx_sales_marketing_country_assignments_type ON sales_marketing_country_assignments(admin_type, is_active);
CREATE INDEX IF NOT EXISTS idx_admin_chat_relationships_admins ON admin_chat_relationships(admin1_id, admin2_id, is_active);
CREATE INDEX IF NOT EXISTS idx_admin_chat_relationships_country ON admin_chat_relationships(country_id, is_active);
CREATE INDEX IF NOT EXISTS idx_system_admin_chat_access_admin ON system_admin_chat_access(admin_id, is_active);
CREATE INDEX IF NOT EXISTS idx_system_admin_chat_access_system_admin ON system_admin_chat_access(system_admin_id, is_active);

-- 7. Create stored procedures for automatic chat room creation
CREATE OR REPLACE FUNCTION create_admin_chat_room(
    p_admin1_id BIGINT,
    p_admin2_id BIGINT,
    p_country_id BIGINT DEFAULT NULL,
    p_relationship_type VARCHAR DEFAULT 'country_linked'
) RETURNS VARCHAR AS $$
DECLARE
    v_chat_room_id VARCHAR;
    v_admin1_user_id BIGINT;
    v_admin2_user_id BIGINT;
    v_admin1_name VARCHAR;
    v_admin2_name VARCHAR;
    v_country_name VARCHAR;
    v_chat_room_name VARCHAR;
BEGIN
    -- Get admin user details
    SELECT user_id, CONCAT(u.first_name, ' ', u.last_name) 
    INTO v_admin1_user_id, v_admin1_name
    FROM administrators a
    JOIN users u ON a.user_id = u.id
    WHERE a.id = p_admin1_id;
    
    SELECT user_id, CONCAT(u.first_name, ' ', u.last_name) 
    INTO v_admin2_user_id, v_admin2_name
    FROM administrators a
    JOIN users u ON a.user_id = u.id
    WHERE a.id = p_admin2_id;
    
    -- Get country name if applicable
    IF p_country_id IS NOT NULL THEN
        SELECT name INTO v_country_name FROM localization_countries WHERE id = p_country_id;
    END IF;
    
    -- Generate chat room name
    IF p_country_id IS NOT NULL AND v_country_name IS NOT NULL THEN
        v_chat_room_name := format('Admin Chat: %s ↔ %s (%s)', v_admin1_name, v_admin2_name, v_country_name);
    ELSE
        v_chat_room_name := format('Admin Chat: %s ↔ %s', v_admin1_name, v_admin2_name);
    END IF;
    
    -- Generate unique chat room ID
    v_chat_room_id := format('admin_chat_%s_%s_%s', p_admin1_id, p_admin2_id, EXTRACT(EPOCH FROM NOW()));
    
    -- Insert into communication_chatroom
    INSERT INTO communication_chatroom (
        id, name, description, chat_type, created_at, updated_at,
        is_archived, is_muted, settings, bbb_session_info
    ) VALUES (
        v_chat_room_id,
        v_chat_room_name,
        CASE 
            WHEN p_country_id IS NOT NULL THEN format('Direct admin chat for country: %s', COALESCE(v_country_name, 'Unknown'))
            ELSE 'Direct admin-to-admin chat'
        END,
        'admin_direct',
        CURRENT_TIMESTAMP,
        CURRENT_TIMESTAMP,
        FALSE,
        FALSE,
        jsonb_build_object(
            'admin1_id', p_admin1_id,
            'admin2_id', p_admin2_id,
            'country_id', p_country_id,
            'relationship_type', p_relationship_type,
            'allow_files', true,
            'allow_voice', true,
            'auto_archive', false
        ),
        '{}'::jsonb
    );
    
    -- Add participants
    INSERT INTO communication_chatparticipant (chat_room_id, user_id, role, joined_at, is_active)
    VALUES 
    (v_chat_room_id, v_admin1_user_id, 'admin', CURRENT_TIMESTAMP, TRUE),
    (v_chat_room_id, v_admin2_user_id, 'admin', CURRENT_TIMESTAMP, TRUE);
    
    -- Update admin_chat_relationships with chat room ID
    INSERT INTO admin_chat_relationships (
        admin1_id, admin2_id, relationship_type, country_id,
        chat_room_id, is_active
    ) VALUES (
        p_admin1_id, p_admin2_id, p_relationship_type, p_country_id,
        v_chat_room_id, TRUE
    )
    ON CONFLICT (admin1_id, admin2_id, country_id) 
    DO UPDATE SET 
        chat_room_id = v_chat_room_id,
        updated_at = CURRENT_TIMESTAMP,
        is_active = TRUE;
    
    RETURN v_chat_room_id;
END;
$$ LANGUAGE plpgsql;

-- 8. Function to auto-create system admin chat for each admin
CREATE OR REPLACE FUNCTION setup_system_admin_chat(p_admin_id BIGINT) RETURNS VARCHAR AS $$
DECLARE
    v_system_admin_id BIGINT;
    v_chat_room_id VARCHAR;
BEGIN
    -- Find a system admin
    SELECT id INTO v_system_admin_id 
    FROM administrators 
    WHERE is_system_admin = TRUE AND is_active = TRUE 
    LIMIT 1;
    
    IF v_system_admin_id IS NULL THEN
        RAISE EXCEPTION 'No system admin found';
    END IF;
    
    -- Create chat room using existing function
    v_chat_room_id := create_admin_chat_room(p_admin_id, v_system_admin_id, NULL, 'system_support');
    
    -- Record in system_admin_chat_access
    INSERT INTO system_admin_chat_access (admin_id, system_admin_id, chat_room_id)
    VALUES (p_admin_id, v_system_admin_id, v_chat_room_id)
    ON CONFLICT (admin_id, system_admin_id) 
    DO UPDATE SET chat_room_id = v_chat_room_id, updated_at = CURRENT_TIMESTAMP;
    
    RETURN v_chat_room_id;
END;
$$ LANGUAGE plpgsql;

-- 9. Function to auto-setup country-linked admin chats
CREATE OR REPLACE FUNCTION setup_country_linked_admin_chats() RETURNS void AS $$
DECLARE
    exec_record RECORD;
    hr_record RECORD;
    sales_record RECORD;
    chat_room_id VARCHAR;
BEGIN
    -- Setup chats between executives and HR admins for same countries
    FOR exec_record IN 
        SELECT eca.executive_admin_id, eca.country_id
        FROM executive_country_assignments eca
        WHERE eca.is_active = TRUE
    LOOP
        FOR hr_record IN
            SELECT hca.hr_admin_id
            FROM hr_admin_country_assignments hca
            WHERE hca.country_id = exec_record.country_id AND hca.is_active = TRUE
        LOOP
            -- Create chat between executive and HR admin
            chat_room_id := create_admin_chat_room(
                exec_record.executive_admin_id, 
                hr_record.hr_admin_id,
                exec_record.country_id,
                'executive_hr'
            );
        END LOOP;
        
        -- Setup chats between executives and sales/marketing admins for same countries
        FOR sales_record IN
            SELECT smca.sales_marketing_admin_id
            FROM sales_marketing_country_assignments smca
            WHERE smca.country_id = exec_record.country_id AND smca.is_active = TRUE
        LOOP
            chat_room_id := create_admin_chat_room(
                exec_record.executive_admin_id,
                sales_record.sales_marketing_admin_id,
                exec_record.country_id,
                'executive_sales'
            );
        END LOOP;
    END LOOP;
    
    -- Setup chats between HR admins and sales/marketing admins for same countries
    FOR hr_record IN
        SELECT hca.hr_admin_id, hca.country_id
        FROM hr_admin_country_assignments hca
        WHERE hca.is_active = TRUE
    LOOP
        FOR sales_record IN
            SELECT smca.sales_marketing_admin_id
            FROM sales_marketing_country_assignments smca
            WHERE smca.country_id = hr_record.country_id AND smca.is_active = TRUE
        LOOP
            chat_room_id := create_admin_chat_room(
                hr_record.hr_admin_id,
                sales_record.sales_marketing_admin_id,
                hr_record.country_id,
                'hr_sales'
            );
        END LOOP;
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- 10. Create views for admin chat dashboards
CREATE OR REPLACE VIEW admin_chat_dashboard AS
SELECT 
    acr.id AS relationship_id,
    acr.admin1_id,
    a1.admin_id AS admin1_code,
    CONCAT(u1.first_name, ' ', u1.last_name) AS admin1_name,
    a1.admin_type AS admin1_type,
    acr.admin2_id,
    a2.admin_id AS admin2_code,
    CONCAT(u2.first_name, ' ', u2.last_name) AS admin2_name,
    a2.admin_type AS admin2_type,
    acr.relationship_type,
    acr.country_id,
    c.name AS country_name,
    acr.chat_room_id,
    cr.name AS chat_room_name,
    acr.last_chat_at,
    acr.chat_count,
    acr.is_active
FROM admin_chat_relationships acr
JOIN administrators a1 ON acr.admin1_id = a1.id
JOIN users u1 ON a1.user_id = u1.id
JOIN administrators a2 ON acr.admin2_id = a2.id
JOIN users u2 ON a2.user_id = u2.id
LEFT JOIN localization_countries c ON acr.country_id = c.id
LEFT JOIN communication_chatroom cr ON acr.chat_room_id = cr.id;

CREATE OR REPLACE VIEW executive_coverage_dashboard AS
SELECT 
    eca.id,
    a.admin_id AS executive_code,
    CONCAT(u.first_name, ' ', u.last_name) AS executive_name,
    c.name AS country,
    c.region AS continent,
    eca.region_level,
    eca.assignment_type,
    COUNT(DISTINCT hca.hr_admin_id) AS hr_admins_covered,
    COUNT(DISTINCT smca.sales_marketing_admin_id) AS sales_marketing_admins_covered,
    COUNT(DISTINCT i.id) AS instructors_managed,
    COUNT(DISTINCT s.id) AS students_managed,
    eca.assigned_at,
    eca.is_active
FROM executive_country_assignments eca
JOIN administrators a ON eca.executive_admin_id = a.id
JOIN users u ON a.user_id = u.id
JOIN localization_countries c ON eca.country_id = c.id
LEFT JOIN hr_admin_country_assignments hca ON eca.country_id = hca.country_id AND hca.is_active = TRUE
LEFT JOIN sales_marketing_country_assignments smca ON eca.country_id = smca.country_id AND smca.is_active = TRUE
LEFT JOIN instructors i ON eca.country_id = i.assignment_country_id AND i.is_active = TRUE
LEFT JOIN students s ON i.id = s.instructor_id
WHERE eca.is_active = TRUE
GROUP BY eca.id, a.admin_id, u.first_name, u.last_name, c.name, c.region, eca.region_level, eca.assignment_type, eca.assigned_at, eca.is_active;

-- 11. Update some existing admins to be executives, sales, marketing, system
UPDATE administrators 
SET is_executive_admin = TRUE, admin_type = 'executive'
WHERE id = 2; -- Make super admin also an executive

UPDATE administrators 
SET is_system_admin = TRUE
WHERE id = 1; -- Make first admin a system admin

-- Create some sales/marketing admins
INSERT INTO administrators (admin_id, user_id, admin_type, is_sales_admin, is_marketing_admin, is_active)
SELECT 
    'SALES-' || substring(md5(random()::text), 1, 8),
    id,
    'sales_marketing',
    TRUE,
    TRUE,
    TRUE
FROM users 
WHERE role_id = 1 AND email LIKE '%@hosiacademy%'
LIMIT 3;

-- 12. Setup initial country assignments
INSERT INTO executive_country_assignments (executive_admin_id, country_id, region_level, assignment_type)
SELECT 
    a.id,
    c.id,
    'country',
    'executive_coverage'
FROM administrators a
CROSS JOIN localization_countries c
WHERE a.is_executive_admin = TRUE AND c.name IN ('Zimbabwe', 'South Africa', 'Nigeria', 'Kenya', 'Ghana')
LIMIT 10;

-- Setup sales/marketing country assignments
INSERT INTO sales_marketing_country_assignments (sales_marketing_admin_id, country_id, admin_type, assignment_type)
SELECT 
    a.id,
    c.id,
    CASE WHEN random() < 0.5 THEN 'sales' ELSE 'marketing' END,
    'sales_coverage'
FROM administrators a
CROSS JOIN localization_countries c
WHERE (a.is_sales_admin = TRUE OR a.is_marketing_admin = TRUE) 
AND c.name IN ('Zimbabwe', 'South Africa', 'Nigeria', 'Kenya', 'Ghana')
LIMIT 15;

-- 13. Setup automatic system admin chats for all admins
DO $$
DECLARE
    admin_record RECORD;
BEGIN
    FOR admin_record IN SELECT id FROM administrators WHERE is_active = TRUE
    LOOP
        BEGIN
            PERFORM setup_system_admin_chat(admin_record.id);
        EXCEPTION WHEN OTHERS THEN
            RAISE NOTICE 'Failed to setup system admin chat for admin %: %', admin_record.id, SQLERRM;
        END;
    END LOOP;
END;
$$;

-- 14. Setup country-linked admin chats
SELECT setup_country_linked_admin_chats();

-- ============================================================================
-- SYSTEM READY - PRINT SUMMARY
-- ============================================================================
SELECT '✅ ADMIN CHAT SYSTEM IMPLEMENTED SUCCESSFULLY' AS message;
"

def run_sql_in_docker():
    """Run SQL commands in PostgreSQL Docker container"""
    try:
        # Run SQL commands through docker exec
        cmd = [
            'docker', 'exec', 'lms_db',
            'psql', '-U', 'postgres', '-d', 'hosiacademylms', '-c', SQL_COMMANDS
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully implemented comprehensive admin chat system")
            print(result.stdout[-500:])  # Show last 500 chars
        else:
            print("❌ Failed to execute SQL commands")
            print("STDOUT:", result.stdout[-1000:])
            print("STDERR:", result.stderr[-1000:])
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("Implementing comprehensive admin chat system with country-based relationships...")
    run_sql_in_docker()