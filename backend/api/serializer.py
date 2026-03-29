from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers
from api import models as api_models


#  JWT LOGIN SERIALIZER
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token['full_name'] = user.full_name
        token['username'] = user.username
        token['email'] = user.email
        return token

#  REGISTER
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    username = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = api_models.User
        fields = ('email', 'username', 'password', 'password2', 'full_name')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        user = api_models.User.objects.create(
            full_name=validated_data.get('full_name'),
            email=validated_data.get('email'),
        )

        # safer email split
        if '@' in user.email:
            email_username = user.email.split('@')[0]
            user.username = email_username

        user.set_password(validated_data['password'])
        user.save()
        return user


#  USER
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = api_models.User
        fields = "__all__"


#  PROFILE
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = api_models.Profile
        fields = "__all__"


#  CATEGORY
class CategorySerializer(serializers.ModelSerializer):
    post_count = serializers.SerializerMethodField()

    class Meta:
        model = api_models.Category
        fields = ["id", "title", "image", "slug", "post_count"]

    def get_post_count(self, obj):
        return api_models.Post.objects.filter(category=obj).count()


#  COMMENT
class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = api_models.Comment
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        self.Meta.depth = 0 if request and request.method == 'POST' else 1


#  POST
class PostSerializer(serializers.ModelSerializer):
    comments = serializers.SerializerMethodField()

    class Meta:
        model = api_models.Post
        fields = "__all__"

    def get_comments(self, obj):
        comments = obj.comments()
        return CommentSerializer(comments, many=True, context=self.context).data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        self.Meta.depth = 0 if request and request.method == 'POST' else 1


#  BOOKMARK
class BookmarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = api_models.Bookmark
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        self.Meta.depth = 0 if request and request.method == 'POST' else 1


#  NOTIFICATION
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = api_models.Notification
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        self.Meta.depth = 0 if request and request.method == 'POST' else 1


#  AUTHOR
class AuthorSerializer(serializers.Serializer):
    views = serializers.IntegerField(default=0)
    posts = serializers.IntegerField(default=0)
    likes = serializers.IntegerField(default=0)
    bookmarks = serializers.IntegerField(default=0)

