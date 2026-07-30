from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Concept
from app.schemas import ConceptRead

router = APIRouter(prefix="/api/concepts", tags=["concepts"])


@router.get("", response_model=List[ConceptRead])
def list_concepts(db: Session = Depends(get_db)) -> List[ConceptRead]:
    concepts = db.query(Concept).filter(Concept.active.is_(True)).order_by(Concept.display_order).all()
    return [
        ConceptRead(
            id=concept.id,
            name=concept.name,
            description=concept.description,
            display_order=concept.display_order,
            active=concept.active,
        )
        for concept in concepts
    ]
