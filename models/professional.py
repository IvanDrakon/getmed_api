from core.database import Base
from sqlalchemy import Column, Integer, String, Boolean, func, DateTime, Text, ForeignKey, Float, DECIMAL
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
from dotenv import load_dotenv
import os

load_dotenv()

TAX = os.getenv("TAX")
COMMISSION = os.getenv("COMMISSION")


class Professional(Base):
    __tablename__ = 'professional'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    email = Column(String(255), index=True)
    password_hash = Column(String(255))
    phone = Column(String(20))
    profile_picture = Column(String(300), nullable=True)
    description = Column(Text, nullable=True)
    is_approved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    contract = relationship("Contract", back_populates="professional")
    service_area = relationship("ServiceArea", back_populates="professional")
    schedule_settings = relationship("ScheduleSettings", uselist=False, back_populates="professional")
    payment_summary = relationship("PaymentSummary", back_populates="professional")
    questionnaire = relationship("Questionnaire", back_populates="professional")
    appointment = relationship("Appointment", back_populates="professional")
    rating = relationship("Rating", back_populates="professional")


class Contract(Base):
    __tablename__ = 'contract'

    id = Column(Integer, primary_key=True, index=True)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    signed_at = Column(DateTime(timezone=True), server_default=func.now())

    professional = relationship("Professional", back_populates="contract")


class ServiceArea(Base):
    __tablename__ = 'service_area'

    id = Column(Integer, primary_key=True, index=True)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    address = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    radius_km = Column(Integer)

    professional = relationship("Professional", back_populates="service_area")


class ScheduleSettings(Base):
    __tablename__ = 'schedule_settings'

    id = Column(Integer, primary_key=True, index=True)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    max_appointments_per_day = Column(Integer)
    interval_minutes = Column(Integer)
    price = Column(DECIMAL(10, 2))

    professional = relationship("Professional", back_populates="schedule_settings")


class PaymentSummary(Base):
    __tablename__ = "payment_summary"

    id = Column(Integer, primary_key=True, index=True)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    net_amount = Column(DECIMAL(10, 2), nullable=False)
    commission = Column(DECIMAL(10, 2), default=COMMISSION)
    tax = Column(DECIMAL(10, 2), default=TAX)

    professional = relationship("Professional", back_populates="payment_summary")

    @hybrid_property
    def total_amount(self):
        return (self.net_amount * (1 - self.commission)) * (1 - self.tax)


class Questionnaire(Base):
    __tablename__ = 'questionnaire'

    id = Column(Integer, primary_key=True, index=True)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    title = Column(String(100), nullable=False)
    description = Column(Text)

    professional = relationship("Professional", back_populates="questionnaire")

    question = relationship("QuestionnaireQuestion", back_populates="questionnaire")


class QuestionnaireQuestion(Base):
    __tablename__ = 'questionnaire_question'

    id = Column(Integer, primary_key=True, index=True)
    questionnaire_id = Column(Integer, ForeignKey("questionnaire.id"), nullable=False)
    question_text = Column(String(75), nullable=False)
    requires_photo = Column(Boolean, default=False)

    questionnaire = relationship("Questionnaire", back_populates="question")
