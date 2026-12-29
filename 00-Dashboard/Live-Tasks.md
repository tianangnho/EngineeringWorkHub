# Live tasks (optional Dataview plugin)

```dataview
TABLE project AS Project, status AS Status, priority AS Priority, due AS Due, next_action AS "Next Action"
FROM "03-Tasks"
WHERE status != "done"
SORT priority ASC, due ASC
```
