from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum

# Create your models here.
class Author(models.Model):
    # Связь один-к-одному с моделью User
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='author_profile')
    # Рейтинг пользователя
    rating = models.IntegerField(default=0)
    # Дополнительные поля, например, био
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username

    # Пример расчета рейтинга (логика может быть сложнее)
    def calculate_rating(self):

        return self.rating

    def update_rating(self):
        # 1. Суммарный рейтинг всех статей автора * 3
        # Мы обращаемся к связанным постам через post_set (или related_name, если вы его задали)
        post_rating = self.post_set.aggregate(Sum('rating'))['rating__sum'] or 0
        p_rating = post_rating * 3

        # 2. Суммарный рейтинг всех комментариев самого автора
        # Автор связан с моделью User, поэтому ищем комментарии по self.user
        comment_rating = self.user.comment_set.aggregate(Sum('rating'))['rating__sum'] or 0

        # 3. Суммарный рейтинг всех комментариев К статьям автора
        # Проходим через: Пост автора -> Комментарии к нему
        post_comments_rating = Comment.objects.filter(post__author=self).aggregate(Sum('rating'))['rating__sum'] or 0

        # Итоговый расчет
        self.rating = p_rating + comment_rating + post_comments_rating
        self.save()

class Category(models.Model):
    name_category = models.TextField(unique=True, max_length=250)

    def __str__(self):
        return self.name_category

class Post(models.Model):

    ARTICLE = 'AR'
    NEWS = 'NE'

    TYPES = [(ARTICLE, 'Статья' ), (NEWS, 'Новость')]

    author = models.ForeignKey('Author', on_delete=models.CASCADE)
    categories = models.ManyToManyField('Category', through='PostCategory')

    category_type = models.CharField(max_length=2, choices=TYPES, default=ARTICLE)

    created_at = models.DateTimeField(auto_now_add=True)

    title = models.CharField(max_length=255)
    text = models.TextField()

    rating = models.IntegerField(default=0)

    def like(self):
        self.rating += 1
        self.save()

    def dislike(self):
        self.rating -= 1
        self.save()

    def preview(self):
        # Возвращает 124 символа и многоточие
        return f"{self.text[:124]}..."

    def __str__(self):
        return self.title

class PostCategory(models.Model):
    # Промежуточная модель для связи «многие ко многим»
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    category = models.ForeignKey('Category', on_delete=models.CASCADE)

class Comment(models.Model):
    post = models.ForeignKey('Post', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    text = models.TextField(max_length=255)

    time = models.DateTimeField(auto_now_add=True)

    rating = models.IntegerField(default=0)

    def like(self):
        self.rating += 1
        self.save()

    def dislike(self):
        self.rating -= 1
        self.save()


    def __str__(self):
        # Возвращаем начало текста комментария для удобства в админке
        return f"{self.user.username}: {self.text[:20]}..."