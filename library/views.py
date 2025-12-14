from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.utils import timezone

from .models import Book, IssueBook
from .forms import BookForm, IssueBookForm, SimpleSignupForm


# ================= LOGOUT =================
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


# ================= SIGNUP =================
def signup(request):
    if request.method == 'POST':
        form = SimpleSignupForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            # create user
            User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            messages.success(request, "Account created successfully. Please login.")
            return redirect('login')
    else:
        form = SimpleSignupForm()

    return render(request, 'registration/signup.html', {'form': form})


# ================= BOOK LIST =================
def book_list(request):
    books = Book.objects.all()
    return render(request, 'library/book_list.html', {'books': books})


# ================= ADD BOOK =================
@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Book added successfully.")
            return redirect('book_list')
    else:
        form = BookForm()

    return render(request, 'library/add_book.html', {'form': form})


# ================= UPDATE BOOK =================
@login_required
def update_book(request, id):
    book = get_object_or_404(Book, id=id)

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Book updated successfully.")
            return redirect('book_list')
    else:
        form = BookForm(instance=book)

    return render(request, 'library/update_book.html', {'form': form})


# ================= DELETE BOOK =================
@login_required
def delete_book(request, id):
    book = get_object_or_404(Book, id=id)
    book.delete()
    messages.success(request, "Book deleted successfully.")
    return redirect('book_list')


# ================= ISSUE BOOK =================
@login_required
def issue_book(request):
    if request.method == 'POST':
        form = IssueBookForm(request.POST)
        if form.is_valid():
            issue = form.save(commit=False)
            issue.user = request.user
            issue.save()

            # ----- Email Notification -----
            if request.user.email:
                subject = f"Book Issued: {issue.book.title}"
                message = (
                    f"Hello {request.user.username},\n\n"
                    f"You have successfully issued the book '{issue.book.title}'.\n\n"
                    f"Issue Date: {issue.issue_date}\n"
                    f"Return Date: {issue.return_date}\n\n"
                    f"Library Management System"
                )
                send_mail(subject, message, None, [request.user.email])

            messages.success(request, "Book issued successfully.")
            return redirect('my_books')
    else:
        form = IssueBookForm()

    return render(request, 'library/issue_book.html', {'form': form})


# ================= MY BOOKS =================
@login_required
def my_books(request):
    books = IssueBook.objects.filter(user=request.user)
    return render(request, 'library/my_books.html', {'books': books})


# ================= RETURN BOOK =================
@login_required
def return_book(request, id):
    issue = get_object_or_404(IssueBook, id=id, user=request.user)
    issue.return_date = timezone.now().date()
    issue.save()

    messages.success(request, "Book returned successfully.")
    return redirect('my_books')
