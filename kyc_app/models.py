from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(120))
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255))  # or OAuth subject
    role = Column(Enum("customer", "admin", name="role_enum"), default="customer", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    kyc_status = relationship("KycStatus", uselist=False, back_populates="user", cascade="all, delete-orphan")

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    doc_type = Column(Enum("id_proof", "address_proof", "photo", name="doctype_enum"), nullable=False)
    filename = Column(String(255), nullable=False)
    storage_path = Column(String(500), nullable=False)
    mime_type = Column(String(100), nullable=False)
    size = Column(Integer, nullable=False)
    file_hash = Column(String(128), nullable=False)
    ocr_text = Column(Text)  # optional
    status = Column(Enum("uploaded", "processed", "needs_reupload", "verified", name="docstatus_enum"), default="uploaded")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = relationship("User", back_populates="documents")

class KycStatus(Base):
    __tablename__ = "kyc_status"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    status = Column(Enum("pending", "needs_fix", "verified", name="kycstatus_enum"), default="pending")
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    notes = Column(Text)
    user = relationship("User", back_populates="kyc_status")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=False)
    ip = Column(String(64))
    timestamp = Column(DateTime, default=datetime.utcnow)
    meta_info = Column(Text)

class ValidDocument(Base):
    __tablename__ = "valid_documents"
    id = Column(Integer, primary_key=True)
    doc_type = Column(String(100), unique=True, nullable=False)
    description = Column(String(255))
    required = Column(Boolean, default=True)
    regex_hint = Column(String(255))
