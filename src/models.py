from datetime import datetime

from pydantic import BaseModel, Field

# ---- feature/prediction ----
class HouseFeatures(BaseModel):
    # DATASET: Ames. Ranges are slightly wider than the observed data.
    gr_liv_area: float = Field(ge=300, le=6000)
    overall_qual: int = Field(ge=1, le=10)
    year_built: int = Field(ge=1800, le=2026)
    total_bsmt_sf: float = Field(ge=0, le=6500)
    garage_cars: int = Field(ge=0, le=5)
    full_bath: int = Field(ge=0, le=5)
    bedroom_abvgr: int = Field(ge=0, le=10)
    neighborhood: str = Field(min_length=1)


class PredictionResponse(BaseModel):
    prediction: float


class PredictionRecord(BaseModel):
    id: int
    features: HouseFeatures
    predicted_price: float
    created_at: datetime
