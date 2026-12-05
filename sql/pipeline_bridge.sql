-- One row per opportunity with an opening or ending in-quarter open balance.
WITH periods AS (
    SELECT opportunity_id,
           MAX(CASE WHEN snapshot_date = :opening THEN stage END) AS opening_stage,
           MAX(CASE WHEN snapshot_date = :ending THEN stage END) AS ending_stage,
           MAX(CASE WHEN snapshot_date = :opening THEN close_date END) AS opening_close,
           MAX(CASE WHEN snapshot_date = :ending THEN close_date END) AS ending_close,
           SUM(CASE WHEN snapshot_date = :opening
                     AND close_date >= :start AND close_date < :end
                     AND stage NOT IN ('Closed Won', 'Closed Lost')
                    THEN amount_cents ELSE 0 END) AS opening_cents,
           SUM(CASE WHEN snapshot_date = :ending
                     AND close_date >= :start AND close_date < :end
                     AND stage NOT IN ('Closed Won', 'Closed Lost')
                    THEN amount_cents ELSE 0 END) AS ending_cents
    FROM snapshots
    WHERE snapshot_date IN (:opening, :ending)
    GROUP BY opportunity_id
)
SELECT opportunity_id, opening_stage, ending_stage, opening_close, ending_close,
       opening_cents, ending_cents, ending_cents - opening_cents AS delta_cents,
       CASE
           WHEN opening_cents = 0 AND opening_stage IS NULL THEN 'New to snapshot'
           WHEN opening_cents = 0 AND opening_stage IN ('Closed Won', 'Closed Lost') THEN 'Reopened'
           WHEN opening_cents = 0 THEN 'Pulled into quarter'
           WHEN ending_cents > 0 AND opening_cents <> ending_cents THEN 'Resized'
           WHEN ending_cents > 0 THEN 'Retained'
           WHEN ending_stage IS NULL THEN 'Missing from ending snapshot'
           WHEN ending_close >= :end THEN 'Pushed out'
           WHEN ending_close < :start THEN 'Moved before quarter'
           WHEN ending_stage = 'Closed Won' THEN 'Won'
           WHEN ending_stage = 'Closed Lost' THEN 'Lost'
       END AS movement
FROM periods
WHERE opening_cents > 0 OR ending_cents > 0
ORDER BY opportunity_id;
