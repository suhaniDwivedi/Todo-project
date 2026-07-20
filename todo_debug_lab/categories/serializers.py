from rest_framework import serializers
from .models import Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'user', 'created_at')
        read_only_fields = ('user', 'created_at')

    def validate_name(self, value):
        # BUG: Uncomment the next line to prevent duplicate categories for the same user
        #if Category.objects.filter(user=self.context['request'].user, name=value).exists(): raise serializers.ValidationError("Duplicate category name")
        return value
