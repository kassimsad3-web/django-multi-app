from django.shortcuts import get_object_or_404, render
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .models import Question, Choice, Vote


COUNTRIES = [
    "Afghanistan", "Albanie", "Algérie", "Allemagne", "Angola",
    "Argentine", "Australie", "Autriche",
    "Belgique", "Bénin", "Bolivie", "Brésil", "Bulgarie",
    "Burkina Faso", "Burundi",
    "Canada", "Chili", "Chine", "Colombie", "Congo",
    "Côte d’Ivoire",
    "Danemark",
    "Égypte", "Espagne", "États-Unis",
    "Finlande", "France",
    "Gabon", "Ghana", "Grèce",
    "Inde", "Indonésie", "Irlande", "Italie",
    "Japon",
    "Kenya",
    "Luxembourg",
    "Maroc", "Mexique",
    "Nigéria", "Norvège",
    "Pays-Bas", "Pologne", "Portugal",
    "Qatar",
    "Royaume-Uni", "Roumanie",
    "Sénégal", "Suisse", "Suède",
    "Tunisie", "Turquie",
    "Ukraine",
    "Venezuela",
]

def index(request):
    latest_questions = Question.objects.order_by("-pub_date")[:5]
    return render(
        request,
        "polls/index.html",
        {"latest_questions": latest_questions}
    )


def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    is_country_question = "pays" in question.question_text.lower()

    return render(
        request,
        "polls/detail.html",
        {
            "question": question,
            "is_country_question": is_country_question,
            "countries": COUNTRIES,
        },
    )

@login_required
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    # 🔒 Vérifier si l'utilisateur a déjà voté
    if Vote.objects.filter(user=request.user, question=question).exists():
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "Vous avez déjà voté pour cette question.",
            },
        )

    is_country_question = "pays" in question.question_text.lower()

    try:
        if is_country_question:
            country = request.POST.get("country")

            if not country:
                raise KeyError

            choice, created = Choice.objects.get_or_create(
                question=question,
                choice_text=country
            )
            selected_choice = choice
        else:
            selected_choice = question.choices.get(
                pk=request.POST["choice"]
            )

    except (KeyError, Choice.DoesNotExist):
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "Vous devez choisir une option.",
            },
        )

    else:
        selected_choice.votes += 1
        selected_choice.save()

        # 🧱 Enregistrer le vote (1 utilisateur = 1 vote)
        Vote.objects.create(user=request.user, question=question)

        return HttpResponseRedirect(
            reverse("polls:results", args=(question.id,))
        )


def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    labels = [choice.choice_text for choice in question.choices.all()]
    data = [choice.votes for choice in question.choices.all()]

    return render(
        request,
        "polls/results.html",
        {
            "question": question,
            "labels": labels,
            "data": data,
        },
    )
