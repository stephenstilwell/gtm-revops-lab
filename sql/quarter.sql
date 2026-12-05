-- Bind :as_of, :start and :end as ISO dates. The end bound is exclusive.
SELECT r.territory,
       SUM(CASE WHEN s.stage = 'Closed Won' THEN s.amount_cents ELSE 0 END) AS booked_cents,
       SUM(CASE WHEN s.stage NOT IN ('Closed Won', 'Closed Lost') THEN s.amount_cents ELSE 0 END) AS open_cents,
       SUM(s.stage = 'Closed Won') AS wins,
       SUM(s.stage = 'Closed Lost') AS losses
FROM snapshots AS s
JOIN opportunities AS o USING (opportunity_id)
JOIN reps AS r USING (rep_id)
WHERE s.snapshot_date = :as_of
  AND s.close_date >= :start AND s.close_date < :end
GROUP BY r.territory
ORDER BY r.territory;
