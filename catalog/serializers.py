from rest_framework import serializers

from .models import Product, ProductImage, ProductVariation, WishlistItem


class ProductImageSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_primary', 'sort_order']
        read_only_fields = ['id']


class ProductVariationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = ProductVariation
        fields = ['id', 'sku', 'attributes', 'price', 'stock', 'is_active']
        read_only_fields = ['id']

    def validate_attributes(self, value):
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise serializers.ValidationError('attributes must be an object map of option name to value.')
        return value


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, required=False)
    variations = ProductVariationSerializer(many=True, required=False)

    class Meta:
        model = Product
        fields = [
            'id',
            'seller',
            'name',
            'description',
            'price',
            'currency',
            'stock',
            'image',
            'size_chart',
            'is_active',
            'created_at',
            'updated_at',
            'images',
            'variations',
        ]
        read_only_fields = ['id', 'seller', 'created_at', 'updated_at']

    def create(self, validated_data):
        images_data = validated_data.pop('images', [])
        variations_data = validated_data.pop('variations', [])
        product = super().create(validated_data)
        self._sync_images(product, images_data)
        self._sync_variations(product, variations_data)
        return product

    def update(self, instance, validated_data):
        images_data = validated_data.pop('images', None)
        variations_data = validated_data.pop('variations', None)
        product = super().update(instance, validated_data)

        if images_data is not None:
            self._sync_images(product, images_data)
        if variations_data is not None:
            self._sync_variations(product, variations_data)

        return product

    def _sync_images(self, product, images_data):
        keep_ids = []
        for image_data in images_data:
            image_id = image_data.pop('id', None)
            if image_id:
                try:
                    image_instance = product.images.get(id=image_id)
                except ProductImage.DoesNotExist:
                    continue
                for attr, value in image_data.items():
                    setattr(image_instance, attr, value)
                image_instance.save()
                keep_ids.append(image_instance.id)
            else:
                new_image = ProductImage.objects.create(product=product, **image_data)
                keep_ids.append(new_image.id)

        if keep_ids:
            product.images.exclude(id__in=keep_ids).delete()
        else:
            product.images.all().delete()

    def _sync_variations(self, product, variations_data):
        keep_ids = []
        for variation_data in variations_data:
            variation_id = variation_data.pop('id', None)
            if variation_id:
                try:
                    variation_instance = product.variations.get(id=variation_id)
                except ProductVariation.DoesNotExist:
                    continue
                for attr, value in variation_data.items():
                    setattr(variation_instance, attr, value)
                variation_instance.save()
                keep_ids.append(variation_instance.id)
            else:
                new_variation = ProductVariation.objects.create(product=product, **variation_data)
                keep_ids.append(new_variation.id)

        if keep_ids:
            product.variations.exclude(id__in=keep_ids).delete()
        else:
            product.variations.all().delete()


class WishlistItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )

    class Meta:
        model = WishlistItem
        fields = ['id', 'product', 'product_id', 'added_at']
        read_only_fields = ['id', 'added_at']