-- Campus Event Management Platform - Report Queries

-- 1. Event Popularity Report
-- This query ranks events by the number of registrations

SELECT 
    e.id AS event_id,
    e.title AS event_title,
    e.event_type,
    c.name AS college_name,
    COUNT(r.id) AS registration_count,
    COUNT(a.id) AS attendance_count,
    ROUND(COUNT(a.id) * 100.0 / NULLIF(COUNT(r.id), 0), 2) AS attendance_percentage,
    AVG(f.rating) AS average_rating,
    COUNT(f.id) AS feedback_count
FROM 
    event e
LEFT JOIN 
    registration r ON e.id = r.event_id
LEFT JOIN 
    attendance a ON e.id = a.event_id
LEFT JOIN 
    feedback f ON e.id = f.event_id
LEFT JOIN
    college c ON e.college_id = c.id
GROUP BY 
    e.id, e.title, e.event_type, c.name
ORDER BY 
    registration_count DESC;

-- 2. Student Participation Report
-- This query shows student participation across events

SELECT 
    u.id AS user_id,
    u.username,
    u.first_name,
    u.last_name,
    c.name AS college_name,
    COUNT(DISTINCT r.event_id) AS registered_events,
    COUNT(DISTINCT a.event_id) AS attended_events,
    ROUND(COUNT(DISTINCT a.event_id) * 100.0 / NULLIF(COUNT(DISTINCT r.event_id), 0), 2) AS attendance_rate,
    COUNT(DISTINCT f.event_id) AS feedback_given,
    AVG(f.rating) AS average_rating_given
FROM 
    user u
LEFT JOIN 
    registration r ON u.id = r.user_id
LEFT JOIN 
    attendance a ON u.id = a.user_id
LEFT JOIN 
    feedback f ON u.id = f.user_id
LEFT JOIN
    college c ON u.college_id = c.id
WHERE 
    u.role = 'student'
GROUP BY 
    u.id, u.username, u.first_name, u.last_name, c.name
ORDER BY 
    attended_events DESC;

-- 3. Average Feedback Report
-- This query shows average feedback ratings for events

SELECT 
    e.id AS event_id,
    e.title AS event_title,
    e.event_type,
    c.name AS college_name,
    COUNT(f.id) AS feedback_count,
    AVG(f.rating) AS average_rating,
    COUNT(f.id) * 100.0 / COUNT(a.id) AS feedback_submission_rate
FROM 
    event e
LEFT JOIN 
    attendance a ON e.id = a.event_id
LEFT JOIN 
    feedback f ON e.id = f.event_id
LEFT JOIN
    college c ON e.college_id = c.id
GROUP BY 
    e.id, e.title, e.event_type, c.name
HAVING 
    COUNT(f.id) > 0
ORDER BY 
    average_rating DESC;

-- 4. Top 3 Active Students Report
-- This query identifies the top 3 most active students based on event attendance

SELECT 
    u.id AS user_id,
    u.username,
    u.first_name,
    u.last_name,
    u.email,
    c.name AS college_name,
    COUNT(DISTINCT a.event_id) AS events_attended
FROM 
    user u
JOIN 
    attendance a ON u.id = a.user_id
LEFT JOIN
    college c ON u.college_id = c.id
WHERE 
    u.role = 'student'
GROUP BY 
    u.id, u.username, u.first_name, u.last_name, u.email, c.name
ORDER BY 
    events_attended DESC
LIMIT 3;

-- 5. Events by Type Report
-- This query shows event statistics filtered by event type

SELECT 
    e.event_type,
    COUNT(e.id) AS total_events,
    SUM(e.capacity) AS total_capacity,
    COUNT(r.id) AS total_registrations,
    COUNT(a.id) AS total_attendances,
    ROUND(AVG(f.rating), 2) AS average_rating
FROM 
    event e
LEFT JOIN 
    registration r ON e.id = r.event_id
LEFT JOIN 
    attendance a ON e.id = a.event_id
LEFT JOIN 
    feedback f ON e.id = f.event_id
GROUP BY 
    e.event_type
ORDER BY 
    total_events DESC;

-- 6. College Participation Report
-- This query shows event participation statistics by college

SELECT 
    c.id AS college_id,
    c.name AS college_name,
    COUNT(DISTINCT e.id) AS events_hosted,
    COUNT(DISTINCT u.id) AS registered_students,
    COUNT(DISTINCT r.id) AS total_registrations,
    COUNT(DISTINCT a.id) AS total_attendances,
    ROUND(AVG(f.rating), 2) AS average_feedback
FROM 
    college c
LEFT JOIN 
    event e ON c.id = e.college_id
LEFT JOIN 
    user u ON c.id = u.college_id AND u.role = 'student'
LEFT JOIN 
    registration r ON e.id = r.event_id
LEFT JOIN 
    attendance a ON e.id = a.event_id
LEFT JOIN 
    feedback f ON e.id = f.event_id
GROUP BY 
    c.id, c.name
ORDER BY 
    events_hosted DESC;

-- 7. Monthly Event Statistics Report
-- This query shows event statistics by month

SELECT 
    strftime('%Y-%m', e.start_time) AS month,
    COUNT(DISTINCT e.id) AS total_events,
    SUM(e.capacity) AS total_capacity,
    COUNT(DISTINCT r.id) AS total_registrations,
    COUNT(DISTINCT a.id) AS total_attendances,
    ROUND(AVG(f.rating), 2) AS average_rating
FROM 
    event e
LEFT JOIN 
    registration r ON e.id = r.event_id
LEFT JOIN 
    attendance a ON e.id = a.event_id
LEFT JOIN 
    feedback f ON e.id = f.event_id
GROUP BY 
    month
ORDER BY 
    month DESC;

-- 8. Event Attendance Timeline Report
-- This query shows attendance check-in patterns over time for a specific event

SELECT 
    e.id AS event_id,
    e.title AS event_title,
    strftime('%H:%M', a.check_in_time) AS check_in_hour,
    COUNT(a.id) AS attendees_count
FROM 
    event e
JOIN 
    attendance a ON e.id = a.event_id
WHERE 
    e.id = :event_id  -- Replace with specific event ID or parameter
GROUP BY 
    e.id, e.title, check_in_hour
ORDER BY 
    check_in_hour;