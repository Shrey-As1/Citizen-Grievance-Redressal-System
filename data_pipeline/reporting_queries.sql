-- 1. Complaints by Department
SELECT department_name, COUNT(*) as total_complaints
FROM fact_grievances
GROUP BY department_name;

-- 2. Average Resolution Time by Department
SELECT department_name, AVG(resolution_time_hrs) as avg_resolution_time
FROM fact_grievances
WHERE status = 'Resolved'
GROUP BY department_name;

-- 3. SLA Breach Analysis
SELECT department_name, 
       COUNT(*) FILTER (WHERE is_sla_breach = true) as total_breaches,
       (COUNT(*) FILTER (WHERE is_sla_breach = true) * 100.0 / COUNT(*)) as breach_percentage
FROM fact_grievances
GROUP BY department_name;

-- 4. Status Distribution
SELECT status, COUNT(*) as count
FROM fact_grievances
GROUP BY status;

-- 5. Citizen Satisfaction (Average Rating)
SELECT category_name, AVG(feedback_rating) as avg_rating
FROM fact_grievances
WHERE feedback_rating > 0
GROUP BY category_name;
