from routing import get_routes
from safety import score_route

start = (78.3510, 17.4430)   # (lon, lat)
end   = (78.3600, 17.4520)   # (lon, lat)

routes = get_routes(start, end)
print("Routes returned:", len(routes))
for r in routes:
    s = score_route(r["coords"])
    print(r["route_id"], r["distance"], "km", r["duration"], "min", "->", s)
print("Done")