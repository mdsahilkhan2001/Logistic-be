from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'phone',
            'company_name',
            'address',
            'profile_picture',
            'timezone',
            'date_joined',
            'is_active',
        ]
        read_only_fields = ['id', 'username', 'date_joined', 'is_active']
    email = serializers.EmailField(required=False, allow_blank=True)
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    def validate_email(self, value):
        if value:
            value = value.strip()
            query = User.objects.filter(email__iexact=value)
            if self.instance:
                query = query.exclude(pk=self.instance.pk)
            if query.exists():
                raise serializers.ValidationError('This email is already in use.')
        return value


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'first_name',
            'last_name',
            'role',
            'phone',
            'company_name',
            'address',
            'timezone',
            'profile_picture',
        ]
        extra_kwargs = {
            'email': {'required': True},
            'phone': {'required': False, 'allow_blank': True},
            'company_name': {'required': False, 'allow_blank': True},
            'address': {'required': False, 'allow_blank': True},
            'timezone': {'required': False, 'allow_blank': True},
        }

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def validate_email(self, value):
        if not value:
            raise serializers.ValidationError('Email is required.')
        value = value.strip()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('This email is already registered.')
        return value

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom login serializer that supports username/email/phone identifiers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optional identifier field allows clients to send a single credential value
        self.fields['identifier'] = serializers.CharField(required=False, write_only=True)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims for frontend convenience
        token['role'] = user.role
        token['username'] = user.username
        token['email'] = user.email
        return token

    def validate(self, attrs):
        identifier = attrs.get('identifier') or attrs.get(self.username_field)

        if identifier:
            identifier = str(identifier).strip()
            user = User.objects.filter(
                Q(**{f'{self.username_field}__iexact': identifier})
                | Q(email__iexact=identifier)
                | Q(phone__iexact=identifier)
            ).first()
            if user:
                # Normalise identifier so SimpleJWT can authenticate correctly
                attrs[self.username_field] = getattr(user, self.username_field)

        # Remove helper field before delegating to SimpleJWT logic
        attrs.pop('identifier', None)

        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        data['user_id'] = self.user.id
        data['username'] = self.user.username
        data['email'] = self.user.email
        data['role'] = self.user.role
        return data
