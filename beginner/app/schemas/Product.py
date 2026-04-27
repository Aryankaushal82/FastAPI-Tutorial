from pydantic import BaseModel, EmailStr, Field, AnyUrl,field_validator,model_validator,computed_field
from typing import Annotated, Literal,Optional
from uuid import UUID
from datetime import datetime

#create pydantic

class Seller(BaseModel):
    seller_id:Annotated[UUID,Field(
        description="UUID of the seller",
        example="73cbdd06-5668-4e52-b172-e765f8468398"
    )]
    name:Annotated[str,Field(
        min_length=2,
        max_length=50,
        description="Name of the seller. Must be between 2 and 50 characters.",
        example="Mi Store"
    )]
    email:Annotated[EmailStr,Field(
        description="Email address of the seller. Must be a valid email format.",
        example="seller@mistore.com"
    )]
    website:Annotated[AnyUrl,Field(
        description="Website URL of the seller. Must be a valid URL format.",
        example="https://www.mistore.in"
    )]
    @field_validator("email",mode="after")
    @classmethod
    def validate_email(cls,value:str):
        domains = ["mistore.com", "example.com", "test.com","hpinfo.com"]
        domain = value.split("@")[-1]
        if domain not in domains:
            raise ValueError(f"You Domain is not valid: {domain}.")
        return value

class Dimensions(BaseModel):
    length:Annotated[float,Field(
        gt=0,
        description="Length of the product in centimeters. Must be greater than 0.",
        example=27.4
    )]
    width:Annotated[float,Field(
        gt=0,
        description="Width of the product in centimeters. Must be greater than 0.",
        example=20.8
    )]
    height:Annotated[float,Field(
        gt=0,
        description="Height of the product in centimeters. Must be greater than 0.",
        example=1.9
    )]

class Product(BaseModel):
    id:Annotated[UUID, Field(description="UUID of the product", example="0005a4ea-ce3f-4dd7-bee0-f4ccc70fea6a")]
    sku:Annotated[str,Field(min_length=3, max_length=50, description="SKU must be between 3 and 50 characters, and can only contain letters and numbers.", default="ABC123")]
    name:Annotated[str,Field(
        min_length=3, 
        max_length=100, 
        description="Name of the product. Must be between 3 and 100 characters.", 
        example="Xiaomi Model Pro",
        title="Product Name"
    )]
    description:Annotated[str,Field(
        min_length=10, 
        max_length=1000, 
        description="Detailed description of the product. Must be between 10 and 1000 characters.", 
        example="Official Xiaomi product with manufacturer warranty",
        title="Product Description"
    )]
    category:Annotated[str,Field(
        min_length=3, 
        max_length=50, 
        description="Category of the product. Must be between 3 and 50 characters.", 
        example="laptops",
        title="Product Category"
    )]
    brand:Annotated[str,Field(
        min_length=2,
        max_length=50,
        description="Brand of the product. Must be between 2 and 50 characters.",
        example="Xiaomi",
        title="Product Brand"
    )]
    price:Annotated[float,Field(
        gt=0,
        description="Price of the product. Must be greater than 0.",
        example=25058.0,
        title="Product Price"
    )]
    currency:Annotated[Literal["INR", "USD", "EUR"],Field(
        min_length=3,
        max_length=3,
        description="Currency code in ISO 4217 format. Must be exactly 3 characters.",
        example="INR",
        title="Currency Code",
        default="INR"
    )]
    discount_percent:Annotated[float,Field(
        ge=0,
        le=100,
        description="Discount percentage for the product. Must be between 0 and 100.",
        example=0,
        title="Discount Percentage"
    )]
    stock:Annotated[int,Field(
        ge=0,
        description="Available stock for the product. Must be 0 or greater.",
        example=45,
        title="Stock Quantity"
    )]
    is_active:Annotated[bool,Field(
        description="Indicates whether the product is active and available for purchase.",
        example=True,
        title="Is Active"
    )]
    rating:Annotated[float,Field(
        ge=0,
        le=5,
        description="Average customer rating for the product. Must be between 0 and 5.",
        example=4.8,
        title="Product Rating"
    )]
    tags:Annotated[Optional[list[str]],Field(
        description="List of tags associated with the product for better searchability.",
        example=["charger", "amoled", "tablet"],
        title="Product Tags",
        default=None,
        max_length=10
    )]
    image_urls:Annotated[list[AnyUrl],Field(
        description="List of URLs pointing to images of the product.",
        example=["https://cdn.example.com/xiaomi/front.png", "https://cdn.example.com/xiaomi/back.png"],
        title="Product Image URLs",
        strict=True,
        min_length=1
    )]
    dimensions_cm: Dimensions
    seller:Seller
    
    created_at:Annotated[datetime,Field(
        description="Timestamp indicating when the product was created.",
        example="2024-09-06T00:00:00Z",
        title="Creation Timestamp"
    )]
    
    
    # used for the validation on spefic field in model
    @field_validator("sku",mode="after")
    @classmethod
    def validate_sku(cls,value:str):
        print("Validating SKU:", value)
        if "-" not in value:
            raise ValueError("SKU must contain at least one hyphen (-) to separate different parts of the SKU.")
        last = value.split("-")[-1]
        if not len(last)==3 and not last.isdigit():
            raise ValueError("The last part of the SKU must be exactly 3 digits.")
        return value


    # used for the validation on whole model
    @model_validator(mode="after")
    @classmethod
    def validate_business_rules(cls,model:"Product"):
        stock = model.stock
        is_active = model.is_active
        if not stock and is_active:
            raise ValueError("A product cannot be active if it has no stock available.")
        
        discount_percent = model.discount_percent
        rating = model.rating
        if discount_percent>0 and rating==0:
            raise ValueError("A product with a discount must have a rating greater than 0.")
        return model


    # helps to add new field based on some computation on other fields
    @computed_field
    @property
    def final_price(self)->float:
        return round(self.price * (1 - self.discount_percent / 100), 2)
    @computed_field
    @property
    def volume_cm3(self)->float:
        d = self.dimensions_cm
        return round(d.length * d.width * d.height, 2)
    
#update pydantic

class SellerUpdate(BaseModel):
    name:Optional[str]=Field(
        min_length=2,
        max_length=50,
        description="Name of the seller. Must be between 2 and 50 characters.",
        example="Mi Store"
    )
    email:Optional[EmailStr]=Field(
        description="Email address of the seller. Must be a valid email format.",
        example="seller@mistore.com"
    )
    website:Optional[AnyUrl]=Field(
        description="Website URL of the seller. Must be a valid URL format.",
        example="https://www.mistore.in"
    )
    @field_validator("email",mode="after")
    @classmethod
    def validate_email(cls,value:str):
        domains = ["mistore.com", "example.com", "test.com","hpinfo.com"]
        domain = value.split("@")[-1]
        if domain not in domains:
            raise ValueError(f"You Domain is not valid: {domain}.")
        return value

class DimensionsUpdate(BaseModel):
    length:Optional[float]=Field(
        gt=0,
        description="Length of the product in centimeters. Must be greater than 0.",
        example=27.4
    )
    width:Optional[float]=Field(
        gt=0,
        description="Width of the product in centimeters. Must be greater than 0.",
        example=20.8
    )
    height:Optional[float]=Field(
        gt=0,
        description="Height of the product in centimeters. Must be greater than 0.",
        example=1.9
    )

class ProductUpdate(BaseModel):

    name:Optional[str]=Field(
        min_length=3, 
        max_length=100, 
        description="Name of the product. Must be between 3 and 100 characters.", 
        example="Xiaomi Model Pro",
        title="Product Name"
    )
    description:Optional[str]=Field(
        min_length=10, 
        max_length=1000, 
        description="Detailed description of the product. Must be between 10 and 1000 characters.", 
        example="Official Xiaomi product with manufacturer warranty",
        title="Product Description"
    )
    category:Optional[str]=Field(
        min_length=3, 
        max_length=50, 
        description="Category of the product. Must be between 3 and 50 characters.", 
        example="laptops",
        title="Product Category"
    )
    brand:Optional[str]=Field(
        min_length=2,
        max_length=50,
        description="Brand of the product. Must be between 2 and 50 characters.",
        example="Xiaomi",
        title="Product Brand"
    )
    price:Optional[float]=Field(
        gt=0,
        description="Price of the product. Must be greater than 0.",
        example=25058.0,
        title="Product Price"
    )
    currency:Optional[Literal["INR", "USD", "EUR"]]=Field(
        min_length=3,
        max_length=3,
        description="Currency code in ISO 4217 format. Must be exactly 3 characters.",
        example="INR",
        title="Currency Code",
        default="INR"
    )
    discount_percent:Optional[float]=Field(
        ge=0,
        le=100,
        description="Discount percentage for the product. Must be between 0 and 100.",
        example=0,
        title="Discount Percentage"
    )
    stock:Optional[int]=Field(
        ge=0,
        description="Available stock for the product. Must be 0 or greater.",
        example=45,
        title="Stock Quantity"
    )
    is_active:Optional[bool]=Field(
        description="Indicates whether the product is active and available for purchase.",
        example=True,
        title="Is Active"
    )
    rating:Optional[float]=Field(
        ge=0,
        le=5,
        description="Average customer rating for the product. Must be between 0 and 5.",
        example=4.8,
        title="Product Rating"
    )
    tags:Optional[list[str]]=Field(
        description="List of tags associated with the product for better searchability.",
        example=["charger", "amoled", "tablet"],
        title="Product Tags",
        default=None,
        max_length=10
    )
    image_urls:Optional[list[AnyUrl]]=Field(
        description="List of URLs pointing to images of the product.",
        example=["https://cdn.example.com/xiaomi/front.png", "https://cdn.example.com/xiaomi/back.png"],
        title="Product Image URLs",
        strict=True,
        min_length=1
    )
    dimensions_cm: DimensionsUpdate
    seller:SellerUpdate
    
    
    # used for the validation on spefic field in model

    # used for the validation on whole model
    @model_validator(mode="after")
    @classmethod
    def validate_business_rules(cls,model:"Product"):
        stock = model.stock
        is_active = model.is_active
        if not stock and is_active:
            raise ValueError("A product cannot be active if it has no stock available.")
        
        discount_percent = model.discount_percent
        rating = model.rating
        if discount_percent>0 and rating==0:
            raise ValueError("A product with a discount must have a rating greater than 0.")
        return model


    # helps to add new field based on some computation on other fields
    @computed_field
    @property
    def final_price(self)->float:
        return round(self.price * (1 - self.discount_percent / 100), 2)
    @computed_field
    @property
    def volume_cm3(self)->float:
        d = self.dimensions_cm
        return round(d.length * d.width * d.height, 2)