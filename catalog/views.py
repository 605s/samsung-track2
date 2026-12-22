"""본사 화면: 홈과 상품 목록. 상품 상세·회원 등급·장바구니·주문 화면은 shop_views.py에 있다."""

from django.db.models import Count, IntegerField, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, render

from .models import Category, Product, Review, Stock, Store


def category_nav():
    """종류 필터에 보여 줄 종류와 판매 중인 상품 수(쿼리 1번)."""
    return Category.objects.annotate(active_count=Count("products", filter=Q(products__is_active=True))).order_by(
        "display_order"
    )


def home(request):
    context = {
        "product_count": Product.objects.filter(is_active=True).count(),
        "store_count": Store.objects.count(),
        "open_store_count": Store.objects.filter(is_open=True).count(),
        "review_count": Review.objects.count(),
        "categories": category_nav(),
    }
    return render(request, "catalog/home.html", context)


def _sum_per_product(queryset, field, func):
    """상품 하나의 합계 · 개수를 재는 서브쿼리. 재고와 리뷰를 한 JOIN으로 합치면 행이 서로 곱해지므로 따로 잰다."""
    return Subquery(
        queryset.filter(product=OuterRef("pk")).order_by().values("product").annotate(value=func(field)).values("value"),
        output_field=IntegerField(),
    )


def product_list(request):
    """본사 상품 목록. ?category=<slug>로 종류를 고른다. 판매 중지 상품은 보여 주지 않는다(R1).

    상품 수와 상관없이 쿼리 수가 같도록, 줄마다 필요한 값을 한 번에 읽는다.
    종류는 JOIN, 재료는 prefetch, 영업 매장 재고 합계(R4)와 숨김을 뺀 리뷰 합계 · 수(R5)는 상품별 서브쿼리.
    화면 형식(재료 3개 · 품절 · 반올림)은 모델 속성(catalog/models.py)이 그대로 맡는다.
    """
    open_stocks = Stock.objects.filter(store__is_open=True)
    visible_reviews = Review.objects.filter(is_hidden=False)
    products = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("ingredients")
        .annotate(
            open_stock_total=Coalesce(_sum_per_product(open_stocks, "quantity", Sum), 0),
            visible_review_total=_sum_per_product(visible_reviews, "rating", Sum),
            visible_review_count=Coalesce(_sum_per_product(visible_reviews, "id", Count), 0),
        )
        .order_by("category__display_order", "name")
    )
    selected = None
    slug = request.GET.get("category")
    if slug:
        selected = get_object_or_404(Category, slug=slug)
        products = products.filter(category=selected)
    context = {
        "products": products,
        "categories": category_nav(),
        "selected": selected,
    }
    return render(request, "catalog/product_list.html", context)
