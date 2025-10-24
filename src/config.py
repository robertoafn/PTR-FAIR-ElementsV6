"""Central configuration for dataset naming, schema versioning and soft QA.

Keep thresholds here so QA text and logic stay auditable and adjustable without code edits.
"""

# Naming/versioning
DATASET_BASE_NAME = "PTR_Master_PhysChem_FAIR_Validated_"
DATASET_VERSION = "v6_0"
SCHEMA_VERSION = "1.0.0"

# Soft QA parameters (informational checks only)
# Ambient temperature (K) used in StandardState coherence checks
T_AMBIENT_K = 298.15

# Heuristic density thresholds by state at ambient conditions (g/cm3)
DENSITY_THRESHOLDS = {
	"Gas": {"max": 0.05},
	"Liquid": {"min": 0.2},
	"Solid": {"min": 0.3},
}

# Elements known to sublime or have atypical Mp/Bp ordering in sources (Symbol codes)
SUBLIMATION_SYMBOLS = {"As"}

# Optional environment overrides (runtime-configurable without code changes)
import os
import json

_env_T = os.getenv("PTR_T_AMBIENT_K")
if _env_T:
	try:
		T_AMBIENT_K = float(_env_T)
	except ValueError:
		pass

_env_thresh = os.getenv("PTR_DENSITY_THRESHOLDS")
if _env_thresh:
	try:
		_user = json.loads(_env_thresh)
		if isinstance(_user, dict):
			# overlay user values
			for k, v in _user.items():
				if k in DENSITY_THRESHOLDS and isinstance(v, dict):
					DENSITY_THRESHOLDS[k].update({kk: float(vv) for kk, vv in v.items() if isinstance(vv, (int, float, str))})
				elif isinstance(v, dict):
					try:
						DENSITY_THRESHOLDS[k] = {kk: float(vv) for kk, vv in v.items() if isinstance(vv, (int, float, str))}
					except Exception:
						pass
	except Exception:
		pass

_env_subl = os.getenv("PTR_SUBLIMATION_SYMBOLS")
if _env_subl:
	try:
		parts = [p.strip() for p in _env_subl.split(",") if p.strip()]
		if parts:
			SUBLIMATION_SYMBOLS = set(parts)
	except Exception:
		pass

