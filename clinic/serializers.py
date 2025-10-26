from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import DoctorProfile, Appointment
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ('id', 'email', 'full_name', 'role', 'password')

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'full_name', 'role')


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = user.role
        token['full_name'] = user.full_name
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['id'] = self.user.id
        data['email'] = self.user.email
        data['full_name'] = self.user.full_name
        data['role'] = self.user.role
        return data


class DoctorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        source='user',
        queryset=User.objects.filter(role='DOCTOR')
    )

    class Meta:
        model = DoctorProfile
        fields = ('id', 'user', 'user_id', 'specialization', 'available_from', 'available_to')


class AppointmentSerializer(serializers.ModelSerializer):
    doctor = serializers.PrimaryKeyRelatedField(queryset=DoctorProfile.objects.all())
    patient = serializers.PrimaryKeyRelatedField(read_only=True, default=serializers.CurrentUserDefault())

    class Meta:
        model = Appointment
        fields = ('id', 'doctor', 'patient', 'date', 'time', 'status', 'created_at')
        read_only_fields = ('status', 'created_at')

    def validate(self, attrs):
        doctor = attrs.get('doctor')
        date = attrs.get('date')
        time = attrs.get('time')

        if doctor and (time < doctor.available_from or time > doctor.available_to):
            raise serializers.ValidationError("Selected time is outside doctor's available hours.")

        conflict = Appointment.objects.filter(doctor=doctor, date=date, time=time)
        if self.instance:
            conflict = conflict.exclude(pk=self.instance.pk)
        if conflict.exists():
            raise serializers.ValidationError("This time slot is already booked for this doctor.")

        patient = self.context['request'].user
        pat_conflict = Appointment.objects.filter(patient=patient, date=date, time=time)
        if self.instance:
            pat_conflict = pat_conflict.exclude(pk=self.instance.pk)
        if pat_conflict.exists():
            raise serializers.ValidationError("You already have an appointment at this time.")

        return attrs

    def create(self, validated_data):
        request = self.context['request']
        validated_data['patient'] = request.user
        return super().create(validated_data)
