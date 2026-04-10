from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer, LoginSerializer,ChangePasswordSerializer,ProfileUpdateSerializer
from .models import User
from drf_yasg.utils import swagger_auto_schema 

class RegisterView(APIView):
    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        serializer = RegisterSerializer(data= request.data)
        serializer.is_valid(raise_exception= True)
        serializer.save()
        return Response({"message":"User Created"}, status= 201)
    
class LoginView(APIView):
    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data = request.data)
        serializer.is_valid(raise_exception = True)
        
        
        user = authenticate(
            username = serializer.validated_data['email'],
            password = serializer.validated_data['password']
        )
        
        if not user:
            return Response({"error":"Invalid Credentials"}, status=401)
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "access": str(refresh.access_token),
            "refresh":str(refresh)
        })
        
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=ChangePasswordSerializer)
    def post(self, request):
        serializer = ChangePasswordSerializer(data= request.data)
        serializer.is_valid(raise_exception= True)
        user = request.user
        
        #check current password
        if not user.check_password(serializer.validated_data['current_password']):
            return Response(
                {"error":"Current password is Incorrect"},
                status=status.HTTP_400_BAD_REQUEST
           )
        
        #set new password(auto hashed)
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({"message":"Password updated successfully"})
    
class ProfileUpdateView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=ProfileUpdateSerializer)
    def put(self,request):
        user = request.user
        serializer = ProfileUpdateSerializer(
            user,
            data = request.data,
            partial = True   
        )
        
        serializer.is_valid(raise_exception= True)
        serializer.save()
        return Response({
            "message":"Profile updated succesfully",
            "data":serializer.data
        })
        
        
