from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from api import views as api_views

urlpatterns = [

    #  AUTH
    path('user/token/', api_views.MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('user/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('user/register/', api_views.RegisterView.as_view(), name='register'),
    path('user/profile/<int:user_id>/', api_views.ProfileView.as_view(), name='profile'),
    path('user/password-reset/<str:email>/', api_views.PasswordResetView.as_view(), name='password_reset'),
    path('user/password-change/', api_views.PasswordChangeView.as_view(), name='password_change'),

    #  CATEGORY
    path('post/category/list/', api_views.CategoryListAPIView.as_view(), name='category_list'),
    path('post/category/posts/<str:category_slug>/', api_views.PostCategoryListAPIView.as_view(), name='category_posts'),

    #  POSTS
    path('post/list/', api_views.PostListAPIView.as_view(), name='post_list'),
    path('post/detail/<str:slug>/', api_views.PostDetailAPIView.as_view(), name='post_detail'),


    #  INTERACTIONS
    path('post/like-post/', api_views.LikePostAPIView.as_view(), name='like_post'),
    path('post/comment-post/', api_views.PostCommentAPIView.as_view(), name='comment_post'),
    path('post/bookmark-post/', api_views.BookmarkPostAPIView.as_view(), name='bookmark_post'),

    #  DASHBOARD
    path('author/dashboard/stats/<int:user_id>/', api_views.DashboardStats.as_view(), name='dashboard_stats'),
    path('author/dashboard/post-list/<int:user_id>/', api_views.DashboardPostLists.as_view(), name='dashboard_post_list'),
    path('author/dashboard/comment-list/<int:user_id>/', api_views.DashboardCommentLists.as_view(), name='dashboard_comment_list'),
    path('author/dashboard/noti-list/<int:user_id>/', api_views.DashboardNotificationLists.as_view(), name='dashboard_notifications'),
    path('author/dashboard/noti-mark-seen/', api_views.DashboardMarkNotificationSeen.as_view(), name='dashboard_mark_notification_seen'),
    path('author/dashboard/reply-comment/', api_views.DashboardReplyCommentAPIView.as_view(), name='dashboard_reply_comment'),
    path('author/dashboard/post-create/', api_views.DashboardPostCreateAPIView.as_view(), name='dashboard_post_create'),
    path('author/dashboard/post-detail/<int:user_id>/<int:post_id>/', api_views.DashboardPostEditAPIView.as_view(), name='dashboard_post_update'),
]
