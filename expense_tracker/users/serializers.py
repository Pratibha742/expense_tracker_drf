from rest_framework import serializers
from .models import User
import re


def validate_strong_password(value):
        if len(value) < 8:
            raise serializers.ValidationError("Min 8 chars required")
        if not re.search(r'[A-Z]', value):
            raise serializers.ValidationError("Must include uppercase")
        if not re.search(r'[a-z]', value):
            raise serializers.ValidationError("Must include lowercase")
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Must include number")
        return value
    
    
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only = True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'password']
        
        
    def validate_password(self, value):
        return validate_strong_password(value)
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
    
class LoginSerializer(serializers.Serializer):
        email = serializers.EmailField()
        password = serializers.CharField()
        
class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField()
    
    def validate_new_password(self, value):
        return validate_strong_password(value)
    
class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username','phone','currency', 'timezone']
        
    def validate_phone(self, value):
        if not value.isdigit():
            raise serializers.ValidationError("Phone must be numeric")
        return value
    