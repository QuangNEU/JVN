from rest_framework import serializers
from .models import CV, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'tag_name']


class CVSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = CV
        fields = ['id', 'title', 'file', 'level', 'tags', 'created_at', 'is_default']


class CVUploadSignatureSerializer(serializers.Serializer):
    filename = serializers.CharField(max_length=255, required=False, default='cv.pdf')
    file_size = serializers.IntegerField(required=False, min_value=1)
    content_type = serializers.CharField(max_length=100, required=False, default='application/pdf')


class CVCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    file = serializers.FileField(required=False)
    file_public_id = serializers.CharField(max_length=255, required=False)
    level = serializers.ChoiceField(CV.LEVEL_CHOICES)
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True,
    )

    def validate(self, attrs):
        if not attrs.get('file') and not attrs.get('file_public_id'):
            raise serializers.ValidationError({'file': 'Vui lòng cung cấp tệp CV hoặc file_public_id đã tải lên.'})
        return attrs


class CVUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False)
    file = serializers.FileField(required=False)
    file_public_id = serializers.CharField(max_length=255, required=False)
    level = serializers.ChoiceField(CV.LEVEL_CHOICES, required=False)
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True,
    )
