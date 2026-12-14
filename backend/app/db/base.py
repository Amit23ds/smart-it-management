from enum import Enum

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def enum_type(enum_class: type[Enum]) -> SQLAlchemyEnum:
    return SQLAlchemyEnum(
        enum_class,
        values_callable=lambda members: [member.value for member in members],
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        name=enum_class.__name__.lower(),
    )
