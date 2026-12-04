from rest_framework import generics, permissions, serializers
from recipes.models import Recipe
from recipes.serializers import RecipeSerializer
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse, inline_serializer


@extend_schema(
    tags=['Recipes'],
    summary='List all recipes',
    description=(
        'Returns a list of all available recipes, including '
        'their categories, ingredients, quantities and owners.'
        ' No authentication is required.'
    ),
    responses={200: RecipeSerializer(many=True)},
)
class RecipeListAPIView(generics.ListAPIView):
    queryset = Recipe.objects.select_related(
        'owner', 'category'
    ).prefetch_related('recipe_ingredients__ingredient')
    serializer_class = RecipeSerializer
    permission_classes = (permissions.AllowAny,)


@extend_schema(
    tags=['Recipes'],
    summary='Retrieve recipe details',
    description=(
        'Returns detailed information about a specific recipe '
        'identified by its unique ID. '
        'No authentication is required.'
    ),
    parameters=[
        OpenApiParameter(
            name='id',
            type=int,
            location=OpenApiParameter.PATH,
            required=True,
            description='The unique ID of the recipe.',
        ),
    ],
    responses={
        200: RecipeSerializer,
        404: OpenApiResponse(
            response=inline_serializer(
                name='RecipeNotFound',
                fields={'detail': serializers.CharField()},
            ),
            description='Recipe not found.',
        ),
    },
)
class RecipeDetailAPIView(generics.RetrieveAPIView):
    queryset = Recipe.objects.select_related(
        'owner', 'category'
    ).prefetch_related('recipe_ingredients__ingredient')
    serializer_class = RecipeSerializer
    permission_classes = (permissions.AllowAny,)
