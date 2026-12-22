"""관리 화면 메뉴 묶음 — Wagtail 6에서 없어진 contrib.modeladmin 대신 스니펫 ViewSet으로 같은 묶음을 만든다."""

from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from bakerydemo.base.models import FooterText, People
from bakerydemo.breads.models import BreadIngredient, BreadType, Country


class BreadIngredientViewSet(SnippetViewSet):
    model = BreadIngredient
    search_fields = ("name",)


class BreadTypeViewSet(SnippetViewSet):
    model = BreadType
    search_fields = ("title",)


class BreadCountryViewSet(SnippetViewSet):
    model = Country
    search_fields = ("title",)


class BreadMenuGroup(SnippetViewSetGroup):
    menu_label = "Bread Categories"
    menu_icon = "suitcase"
    menu_order = 200
    items = (BreadIngredientViewSet, BreadTypeViewSet, BreadCountryViewSet)


class PeopleViewSet(SnippetViewSet):
    model = People
    menu_label = "People"
    icon = "group"
    list_display = ("first_name", "last_name", "job_title", "thumb_image")
    list_filter = ("job_title",)
    search_fields = ("first_name", "last_name", "job_title")


class FooterTextViewSet(SnippetViewSet):
    model = FooterText
    search_fields = ("body",)


class BakeryMenuGroup(SnippetViewSetGroup):
    menu_label = "Bakery Misc"
    menu_icon = "utensils"
    menu_order = 300
    items = (PeopleViewSet, FooterTextViewSet)


register_snippet(BreadMenuGroup)
register_snippet(BakeryMenuGroup)
