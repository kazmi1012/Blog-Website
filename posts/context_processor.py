def categories(request):

    categories =[
    "Technology",
    "Science",
    "Health",
    "Education",
]

    return ({"categories": categories})