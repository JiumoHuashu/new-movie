from django.contrib import admin
from ..models.movie import Movie, Genre
from ..models.user import UserProfile
from ..models.rating import Rating, Favorite
from ..recommend.models import Recommendation

admin.site.register(Movie)
admin.site.register(Genre)
admin.site.register(UserProfile)
admin.site.register(Rating)
admin.site.register(Favorite)
admin.site.register(Recommendation)



