// get the CSRF token (needed for POST requests from JavaScript)
var csrfToken = document.querySelector('meta[name="csrf-token"]').content;

// 1. Like button: sends the like to the server without reloading the page
var likeButtons = document.querySelectorAll(".like-btn");

for (var i = 0; i < likeButtons.length; i++) {
    likeButtons[i].addEventListener("click", function () {
        var button = this;

        fetch(button.dataset.url, {
            method: "POST",
            headers: { "X-CSRFToken": csrfToken }
        })
            .then(function (response) {
                return response.json();
            })
            .then(function (data) {
                button.querySelector(".count").textContent = data.count;

                if (data.liked) {
                    button.classList.add("liked");
                    button.querySelector(".heart").textContent = "♥";
                } else {
                    button.classList.remove("liked");
                    button.querySelector(".heart").textContent = "♡";
                }
            });
    });
}

// 2. Character counter for the new post box
var postBox = document.getElementById("post-content");
var charCount = document.getElementById("char-count");

if (postBox) {
    postBox.addEventListener("input", function () {
        charCount.textContent = postBox.value.length;

        if (postBox.value.length >= 260) {
            charCount.parentElement.classList.add("limit");
        } else {
            charCount.parentElement.classList.remove("limit");
        }
    });
}

// 3. Ask for confirmation before deleting a post
var confirmForms = document.querySelectorAll(".confirm-form");

for (var j = 0; j < confirmForms.length; j++) {
    confirmForms[j].addEventListener("submit", function (event) {
        if (!confirm(this.dataset.message)) {
            event.preventDefault();
        }
    });
}
