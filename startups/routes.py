from typing import Iterable, List, Optional
import importlib
from fastapi import FastAPI, APIRouter


def register_routes(app: FastAPI, module_paths: Optional[Iterable[str]] = None) -> None:
	"""Register routers on `app`.

	Args:
		app: FastAPI application instance.
		module_paths: Optional iterable of module import paths that expose a
			`router` symbol (e.g. `auth.routes`). If not provided, a small set
			of default modules is attempted (`auth.routes`, `templates.routes`).

	Behavior:
		- Imports each module lazily and includes `module.router` if present.
		- Ignores modules that fail to import or do not expose `router`.

	Example:
		register_routes(app, ["auth.routes", "myapp.extra.routes"])
	"""
	defaults: List[str] = ["auth.routes", "templates.routes"]
	paths = list(module_paths) if module_paths is not None else defaults

	api_router = APIRouter()

	for path in paths:
		try:
			mod = importlib.import_module(path)
		except Exception:
			continue

		router = getattr(mod, "router", None)
		if router is not None:
			api_router.include_router(router)

	# Mount the collected API routers under a versioned prefix
	app.include_router(api_router, prefix="/api/v1")


# class RouterRegistrar:
# 	"""Class-based registrar. Call `RouterRegistrar().register(app)`.

# 	The registrar accepts an optional list of module paths at construction
# 	time to control which routers to include.
# 	"""

# 	def __init__(self, module_paths: Optional[Iterable[str]] = None) -> None:
# 		self.module_paths = list(module_paths) if module_paths is not None else None

# 	def register(self, app: FastAPI) -> None:
# 		register_routes(app, self.module_paths)
