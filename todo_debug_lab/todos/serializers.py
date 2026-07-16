from rest_framework import serializers
from .models import Todo
from categories.models import Category

class TodoSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.none())

    class Meta:
        model = Todo
        fields = ('id', 'title', 'description', 'due_date', 'priority', 'status', 'category', 'user', 'created_at', 'updated_at')
        read_only_fields = ('user', 'created_at', 'updated_at')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            self.fields['category'].queryset = Category.objects.filter(user=request.user)
