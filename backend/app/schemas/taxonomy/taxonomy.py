"""Taxonomy Schemas"""
from pydantic import BaseModel
from typing import List, Optional

class SubjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    usersid: Optional[str] = None
    is_deleted: bool

    class Config:
        from_attributes = True

class GradeResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

class TopicResponse(BaseModel):
    id: str
    name: str
    subject_id: str
    grade_id: str
    description: Optional[str] = None
    is_deleted: bool

    class Config:
        from_attributes = True


class SubjectCreate(BaseModel):
    id: Optional[str] = None
    name: str
    description: Optional[str] = None


class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class GradeCreate(BaseModel):
    id: Optional[str] = None
    name: str
    description: Optional[str] = None


class GradeUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class TopicCreate(BaseModel):
    id: Optional[str] = None
    name: str
    subject_id: str
    grade_id: str
    description: Optional[str] = None


class TopicUpdate(BaseModel):
    name: Optional[str] = None
    subject_id: Optional[str] = None
    grade_id: Optional[str] = None
    description: Optional[str] = None
