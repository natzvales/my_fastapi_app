"""List of route module import paths used by `startups.routes.register_routes`.

This module centralizes which route modules are discovered and mounted
under the application's API router. Add additional route modules by
appending their import path strings to `ROUTE_MODULES`.
"""

# Module import paths (each module should expose a `router` symbol).
ROUTE_MODULES = [
	"auth.routes",
	# add other route modules here, e.g. "templates.routes"
]

__all__ = ["ROUTE_MODULES"]

