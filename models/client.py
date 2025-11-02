from models.professional import Base, Professional
from sqlalchemy import Column, Integer, String, func, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


class Client(Base):
    __tablename__ = "client"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    email = Column(String(255), index=True, nullable=False)
    phone = Column(String(20), nullable=False)
    password_hash = Column(String(255))

    appointment = relationship("Appointment", back_populates="client")
    rating = relationship("Rating", back_populates="client")


class Appointment(Base):
    __tablename__ = "appointment"

    id = Column(Integer, primary_key=True, index=True)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("client.id"), nullable=False)
    schedule_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(250), nullable=False)
    confirmation_code = Column(String(8), nullable=False)

    professional = relationship("Professional", back_populates="appointment")
    client = relationship("Client", back_populates="appointment")

    appointment_cancellation = relationship("AppointmentCancellation",
                                            uselist=False, back_populates="appointment")
    notification = relationship("Notification", back_populates="appointment")
    rating = relationship("Rating", back_populates="appointment")


class AppointmentCancellation(Base):
    __tablename__ = "appointment_cancellation"

    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointment.id"), nullable=False)
    canceled_at = Column(DateTime(timezone=True), server_default=func.now())
    reason = Column(String(500), nullable=False)

    appointment = relationship("Appointment", back_populates="appointment_cancellation")


class Notification(Base):
    __tablename__ = "notification"

    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointment.id"), nullable=False)
    email = Column(String(255), index=True)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())

    appointment = relationship("Appointment", back_populates="notification")


class Rating(Base):
    __tablename__ = "rating"

    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointment.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("client.id"), nullable=False)
    professional_id = Column(Integer, ForeignKey("professional.id"), nullable=False)
    score = Column(Integer, nullable=False)
    comment = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    appointment = relationship("Appointment", back_populates="rating")
    client = relationship("Client", back_populates="rating")
    professional = relationship("Professional", back_populates="rating")
