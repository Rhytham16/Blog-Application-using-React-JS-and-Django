from django.db import models
from django.contrib.auth.models import AbstractUser 
from django.db.models.signals import post_save
from django.utils.text import slugify
from shortuuid.django_fields import ShortUUIDField
import shortuuid
# Create your models here.

class User(AbstractUser):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255, blank=True , null=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.username

    def save(self, *args , **kwargs):
        email_username,mobile = self.email.split('@')
        if self.full_name == "" or self.full_name is None:
            self.full_name = email_username
        if self.username == "" or self.username is None:
            self.username = email_username
        super(User, self).save(*args , **kwargs)
    
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.FileField(upload_to="image",default="default/default_user.jpg", null=True , blank=True)
    full_name = models.CharField(max_length=255, blank=True , null=True)
    bio = models.CharField(max_length=250 , blank=True , null=True)
    about = models.CharField(max_length=500 , blank=True , null=True)
    author = models.BooleanField(default=False)
    country = models.CharField(max_length=100 , blank=True , null=True)
    facebook = models.URLField(blank=True , null=True)
    twitter = models.URLField(blank=True , null=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

    def save(self, *args , **kwargs):
        if self.full_name == "" or self.full_name is None:
            self.full_name = self.user.full_name
        super(Profile, self).save(*args , **kwargs)


def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

post_save.connect(create_user_profile, sender=User)
post_save.connect(save_user_profile, sender=User)


class Category(models.Model):
    title = models.CharField(max_length=100)
    image = models.FileField(upload_to="image", default="True", null=True , blank=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True , null=True)

    def __str__(self):
        return self.title
    
    def save(self, *args , **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super(Category, self).save(*args , **kwargs)

    def post_count(self):
        return Post.objects.filter(category=self).count()
    
class Post (models.Model):

    STATUS = (
        ("Active", "Active"), 
        ("Draft", "Draft"),
        ("Disabled", "Disabled"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE , null=True , blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE , null=True , blank=True)
    title = models.CharField(max_length=255)
    tags= models.CharField(max_length=255, blank=True , null=True)
    description = models.CharField(blank=True , null=True)
    image = models.FileField(upload_to="image", default="True", null=True , blank=True)
    status = models.CharField(max_length=100, choices=STATUS, default='draft')
    view = models.PositiveIntegerField(default=0)
    likes = models.ManyToManyField(User, related_name='likes_user', blank=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True , null=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Post'
    
    def save(self, *args , **kwargs):
        if not self.slug:
            self.slug = slugify(self.title) + "-" + shortuuid.uuid()[:2]

        super(Post, self).save(*args , **kwargs)

    def comments(self):
        return Comment.objects.filter(post=self).order_by('-date')


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    comment = models.TextField()
    reply = models.TextField(blank=True , null=True)
    date= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.post.title
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Comment'

class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.post.title
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Bookmark'

class Notification(models.Model):
    NOTI_TYPE = (
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('bookmark', 'Bookmark'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    type = models.CharField(max_length=100, choices=NOTI_TYPE)
    seen = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.post:
            return f"{self.post.title} - {self.type}"
        else:
            return "Notification"
        
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Notification'
    



