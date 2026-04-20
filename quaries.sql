-- Top 5 ranked competitors
SELECT c.name, r.player_rank
FROM competitor_rankings r
JOIN competitors c ON r.competitor_id = c.competitor_id
ORDER BY r.player_rank ASC
LIMIT 5;

-- Doubles competitions
SELECT competition_name 
FROM competitions 
WHERE type = 'doubles';

-- Spain competitors
SELECT * 
FROM competitors 
WHERE country = 'Spain';

-- Country-wise competitors
SELECT country, COUNT(*) AS count
FROM competitors
GROUP BY country
ORDER BY count DESC;

-- Complex with multiple venues
SELECT cx.complex_name, COUNT(v.venue_id) AS total
FROM complexes cx
JOIN venues v ON cx.complex_id = v.complex_id
GROUP BY cx.complex_name
HAVING COUNT(v.venue_id) > 1;