from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from users.models import User


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "is_active",
            "date_joined",
        )
        read_only_fields = ("id", "date_joined")

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError(
                "RG6 : le rôle doit être ADMIN, MAGASINIER ou GESTIONNAIRE."
            )
        return value


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "role",
        )
        read_only_fields = ("id",)

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError(
                "RG6 : un utilisateur possède un seul rôle parmi ADMIN, MAGASINIER, GESTIONNAIRE."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = User.USERNAME_FIELD

    def validate(self, attrs):
        data = super().validate(attrs)
        data["email"] = self.user.email
        data["role"] = self.user.role
        data["full_name"] = self.user.full_name
        return data
