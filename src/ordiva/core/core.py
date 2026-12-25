from uuid import UUID, uuid4

from pydantic import BaseModel, Field

type Tier = int

type DSLId = UUID
type DSLExpression = (
    str | int | float | bool | None | list[DSLExpression] | dict[str, DSLExpression]
)

type EntityId = UUID
type T3Coord = tuple[int, int]
type T2Coord = tuple[int, int]
type T1Coord = tuple[int]
type Position = tuple[T3Coord, T2Coord, T1Coord]


class DSL(BaseModel):
    id: DSLId = Field(default_factory=uuid4)
    tier: Tier
    scopes: list[str] = Field(default_factory=list)
    params: list[str] = Field(default_factory=list)
    when: DSLExpression = Field(default_factory=list)
    effects: DSLExpression = Field(default_factory=list)


class Entity:
    def __init__(self, tier: Tier, owner: EntityId | None) -> None:
        self.id: EntityId = uuid4()
        self.tier = tier
        self.owner = owner if owner is not None else self.id
        self.dsls: list[DSLId] = []

    def add_dsl(self, dsl: DSL) -> None:
        self.dsls.append(dsl.id)

    def get_dsls(self) -> list[DSLId]:
        return self.dsls


class Environment:
    def __init__(self) -> None:
        self.shape = ((3, 3), (15, 15), (15,))
        self.entities: dict[EntityId, Entity] = {}
        self.positions: dict[EntityId, Position] = {}
        self.positions_r: dict[Position, EntityId] = {}

    def get_entity(self, pos: Position) -> Entity | None:
        entity_id = self.positions_r.get(pos)
        if entity_id is None:
            return
        return self.entities[entity_id]

    def get_owner(self, entity_id: EntityId) -> Entity:
        entity = self.entities[entity_id]
        return self.entities[entity.owner]

    def validate(self, requester: Entity | None, target: Entity | None) -> bool:
        if requester is None:
            return False
        if target is None:
            return True
        target_owner = self.get_owner(target.id)
        return requester.tier > target_owner.tier

    def set_entity(self, entity: Entity, pos: Position) -> bool:
        origin = self.get_entity(pos)
        if not self.validate(entity, origin):
            return False
        entity_pos = self.positions.get(entity.id)
        if entity_pos is not None:
            del self.positions_r[entity_pos]
        self.positions[entity.id] = pos
        self.positions_r[pos] = entity.id
        return True


env = Environment()
