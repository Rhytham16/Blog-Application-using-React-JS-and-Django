from unicodedata import category, name
from urllib import request

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.db.models import Sum, Count
# Restframework
from rest_framework import status
from rest_framework.decorators import api_view, APIView
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.tokens import RefreshToken

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from datetime import datetime

# Others
import json
import random

# Custom Imports
from api import serializer as api_serializer
from api import models as api_models

class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = api_serializer.MyTokenObtainPairSerializer

class RegisterView(generics.CreateAPIView):
    queryset = api_models.User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = api_serializer.RegisterSerializer


class PasswordResetView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, email):
        user = api_models.User.objects.filter(email=email).first()
        if not user:
            return Response({'message': 'If an account exists, a reset link has been generated.'}, status=status.HTTP_200_OK)

        uidb64 = urlsafe_base64_encode(force_bytes(user.id))
        reset_token = default_token_generator.make_token(user)
        reset_link = f"http://127.0.0.1:5173/create-password/?uidb64={uidb64}&reset_token={reset_token}"

        try:
            subject = "Reset your password"
            body = f"Use this link to reset your password: {reset_link}"
            EmailMultiAlternatives(subject=subject, body=body, to=[user.email]).send(fail_silently=True)
        except Exception:
            pass

        return Response({'message': 'Password reset link generated successfully.', 'reset_link': reset_link}, status=status.HTTP_200_OK)


class PasswordChangeView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        uidb64 = request.data.get('uidb64')
        reset_token = request.data.get('reset_token')
        password = request.data.get('password')

        if not uidb64 or not reset_token or not password:
            return Response({'detail': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = api_models.User.objects.get(id=user_id)
        except Exception:
            return Response({'detail': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, reset_token):
            return Response({'detail': 'Invalid or expired reset token.'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(password)
        user.save()
        return Response({'message': 'Password changed successfully.'}, status=status.HTTP_200_OK)

class ProfileView(generics.RetrieveUpdateAPIView):
    queryset = api_models.Profile.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = api_serializer.ProfileSerializer

    def get_object(self):
        user_id = self.kwargs['user_id']
        user=api_models.User.objects.get(id=user_id)
        profile, _ = api_models.Profile.objects.get_or_create(user=user)
        return profile


class CategoryListAPIView(generics.ListAPIView):
    serializer_class = api_serializer.CategorySerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
       return api_models.Category.objects.all() 

class PostCategoryListAPIView(generics.ListAPIView):
    serializer_class = api_serializer.PostSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        category_slug = self.kwargs['category_slug']
        category = api_models.Category.objects.get(slug=category_slug)
        return api_models.Post.objects.filter(category=category,status='Active')


class PostListAPIView(generics.ListAPIView):
    serializer_class = api_serializer.PostSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        return api_models.Post.objects.filter(status='Active').order_by('-view')
    

class PostDetailAPIView(generics.RetrieveAPIView):
    serializer_class = api_serializer.PostSerializer
    permission_classes = (AllowAny,)
    
    def get_object(self):
        slug = self.kwargs['slug']
        post = get_object_or_404(api_models.Post, slug=slug, status='Active')
        post.view += 1
        post.save()
        return post
    
class LikePostAPIView(APIView):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'user_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                'post_id': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
    )
      
    def post(self,request):
        user_id = request.data.get('user_id')
        post_id = request.data.get('post_id')

        user = api_models.User.objects.get(id=user_id)
        post = api_models.Post.objects.get(id=post_id)

        if user in post.likes.all():
            post.likes.remove(user)
            return Response({'message': 'Post unliked successfully.'}, status=status.HTTP_200_OK)
        else:
            post.likes.add(user)
            

            api_models.Notification.objects.create(
                user=post.user, 
                post=post,
                type='like',
            )
            return Response({'message': 'Post liked successfully.'}, status=status.HTTP_200_OK)


class PostCommentAPIView(APIView):

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'post_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                'name': openapi.Schema(type=openapi.TYPE_STRING),
                'email': openapi.Schema(type=openapi.TYPE_STRING),
                'comment': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
    )
    def post(self,request):
        post_id = request.data['post_id']
        name = request.data['name']
        email = request.data['email']
        comment = request.data['comment']

        post = api_models.Post.objects.get(id=post_id)

        api_models.Comment.objects.create(
            post=post,
            name=name,
            email=email,
            comment=comment
        )

        api_models.Notification.objects.create(
            user=post.user, 
            post=post,
            type='comment',
        )
    
        return Response({'message': 'Comment Sent successfully.'}, status=status.HTTP_200_OK)


class BookmarkPostAPIView(APIView):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'user_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                'post_id': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
    )
      
    def post(self,request):
        user_id = request.data.get('user_id')
        post_id = request.data.get('post_id')

        user = api_models.User.objects.get(id=user_id)
        post = api_models.Post.objects.get(id=post_id)
        bookmark = api_models.Bookmark.objects.filter(user=user, post=post).first()
        if bookmark:
            bookmark.delete()
            return Response({'message': 'Post removed from bookmarks successfully.'}, status=status.HTTP_200_OK)
        else:
            api_models.Bookmark.objects.create(user=user, post=post)

        api_models.Notification.objects.create(
            user=post.user, 
            post=post,
            type='bookmark',
        )
    
        return Response({'message': 'Bookmark added successfully.'}, status=status.HTTP_200_OK)

class DashboardStats(generics.ListAPIView):
    serializer_class = api_serializer.AuthorSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        user = api_models.User.objects.get(id=user_id)

        views = api_models.Post.objects.filter(user=user).aggregate(total_views=Sum('view'))['total_views'] or 0
        posts = api_models.Post.objects.filter(user=user).count()
        likes = api_models.Post.objects.filter(user=user).aggregate(total_likes=Count('likes'))['total_likes'] or 0
        bookmark = api_models.Bookmark.objects.filter(post__user=user).count()

        return [{
            'views': views,
            'posts': posts,
            'likes': likes,
            'bookmarks': bookmark,
        }]
    
    def list(self , request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    

class DashboardPostLists(generics.ListAPIView):
    serializer_class = api_serializer.PostSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        user = api_models.User.objects.get(id=user_id)
        return api_models.Post.objects.filter(user=user).order_by('-id')

class DashboardCommentLists(generics.ListAPIView):
    serializer_class = api_serializer.CommentSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        user = api_models.User.objects.get(id=user_id)
        return api_models.Comment.objects.filter(post__user=user).order_by('-id')

class DashboardNotificationLists(generics.ListAPIView): 
    serializer_class = api_serializer.NotificationSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        user = api_models.User.objects.get(id=user_id)

        return api_models.Notification.objects.filter(seen= False, user=user)
    
class DashboardMarkNotificationSeen(APIView):
    def post(self,request):
        noti_id = request.data.get('noti_id')
        notification = api_models.Notification.objects.get(id=noti_id)
        notification.seen = True
        notification.save()

        return Response({'message': 'Notification marked as seen.'}, status=status.HTTP_200_OK)
    
class DashboardReplyCommentAPIView(APIView):

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'comment_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                'reply': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
    )
    def post(self,request):
        comment_id = request.data.get('comment_id')
        reply = request.data.get('reply')

        comment = api_models.Comment.objects.get(id=comment_id)
        comment.reply = reply
        comment.save()

      
        return Response({'message': 'Replied to comment successfully.'}, status=status.HTTP_200_OK)
    
class DashboardPostCreateAPIView(generics.CreateAPIView):
    serializer_class = api_serializer.PostSerializer
    permission_classes = (AllowAny,)

    def create(self, request, *args, **kwargs):
        print(request.data)

        user_id = request.data.get('user_id')
        title = request.data.get('title')
        image = request.data.get('image')
        description = request.data.get('description')
        tags = request.data.get('tags')
        category_id = request.data.get('category')
        post_status = request.data.get('post_status')

        user = api_models.User.objects.get(id=user_id)
        category = api_models.Category.objects.get(id=category_id)

        api_models.Post.objects.create(
            user=user,
            title=title,
            image=image,
            description=description,
            tags=tags,
            category=category,
            status=post_status
        )

        return Response({'message': 'Post created successfully.'}, status=status.HTTP_201_CREATED)
    

class DashboardPostEditAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = api_serializer.PostSerializer
    permission_classes = (AllowAny,)

    def get_object(self): 
        user_id = self.kwargs['user_id']
        post_id = self.kwargs['post_id']
        user = api_models.User.objects.get(id=user_id)

        return api_models.Post.objects.get(id=post_id, user=user)
    
    def update(self, request, *args, **kwargs):
        post_instance = self.get_object()

        title = request.data.get('title')
        image = request.data.get('image')
        description = request.data.get('description')
        tags= request.data.get('tags')
        post_instance.description = description
        post_status = request.data.get('post_status')

        category_id = request.data.get('category')
        category = None
        if category_id:
            try:
                category = api_models.Category.objects.get(id=category_id)
            except api_models.Category.DoesNotExist:
                return Response({'detail': 'Invalid category ID.'}, status=status.HTTP_400_BAD_REQUEST)

        post_instance.title = title

        if image not in (None, "undefined", ""):
            post_instance.image = image

        post_instance.description = description
        post_instance.tags = tags
        if category is not None:
            post_instance.category = category
        post_instance.status = post_status
        post_instance.save()
        return Response({'message': 'Post updated successfully.'}, status=status.HTTP_200_OK)





