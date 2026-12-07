"""Request bodies."""

from pydantic import BaseModel, Field, model_validator

from src.catalogue import COLOURS, PRODUCTS, DispatchKind, Knit, Size, Status, Style


class OrderItemIn(BaseModel):
    style: Style
    colour: str
    size: Size
    knit: Knit | None = None  # required when the style comes in more than one knit; else defaults to its only knit
    quantity: int = Field(ge=1, le=99)
    note: str | None = Field(default=None, max_length=500)  # e.g. an alteration for this piece

    @model_validator(mode="after")
    def check_against_catalogue(self):
        product = PRODUCTS[self.style]
        if self.size not in product["sizes"]:
            raise ValueError(f"{self.style.value} is not available in size {self.size.value}")
        valid_colours = {c.value for c in COLOURS[product["fabric"]]}
        if self.colour not in valid_colours:
            raise ValueError(f"{self.colour} is not a {product['fabric'].value} colour")
        knits = product["knits"]
        if self.knit is None:
            if len(knits) > 1:
                raise ValueError(f"{self.style.value} needs a knit: {', '.join(k.value for k in knits)}")
            self.knit = knits[0]
        elif self.knit not in knits:
            raise ValueError(f"{self.style.value} is not made in {self.knit.value}")
        return self


class CreateOrderIn(BaseModel):
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    items: list[OrderItemIn] = Field(min_length=1)
    notes: str | None = None


class UpdateStatusIn(BaseModel):
    status: Status


class AddStockIn(BaseModel):
    items: list[OrderItemIn] = Field(min_length=1)


class UpdateItemsIn(BaseModel):
    """Applies to every item in `ids`; only the fields sent change."""
    ids: list[str] = Field(min_length=1, max_length=500)
    status: Status | None = None
    note: str | None = Field(default=None, max_length=500)


class CreateDispatchIn(BaseModel):
    kind: DispatchKind
    item_ids: list[str] = Field(min_length=1, max_length=500)
    note: str | None = Field(default=None, max_length=500)
