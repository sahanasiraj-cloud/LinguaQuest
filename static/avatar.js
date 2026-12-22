document.addEventListener("DOMContentLoaded", function () {

    const avatarOptions =
        document.querySelectorAll(".avatar-character-option");

    const selectedAvatarInput =
        document.getElementById("selected-avatar");

    const avatarChoiceName =
        document.getElementById("avatar-choice-name");

    const confirmButton =
        document.getElementById("avatar-confirm-button");

    const confirmText =
        document.getElementById("avatar-confirm-text");

    const confirmIcon =
        document.getElementById("avatar-confirm-icon");

    const avatarForm =
        document.getElementById("avatar-form");


    let selectedAvatar = null;


    avatarOptions.forEach(function (option) {

        option.addEventListener("click", function () {

            console.log("Avatar clicked:", option.dataset.avatar);

            avatarOptions.forEach(function (otherOption) {

                otherOption.classList.remove(
                    "avatar-option-selected"
                );

            });


            option.classList.add(
                "avatar-option-selected"
            );


            selectedAvatar =
                option.dataset.avatar;


            const avatarName =
                option.dataset.name;


            selectedAvatarInput.value =
                selectedAvatar;


            avatarChoiceName.textContent =
                avatarName +
                " selected ✓";


            confirmButton.disabled =
                false;


            confirmButton.classList.remove(
                "avatar-confirm-locked"
            );


            confirmButton.classList.add(
                "avatar-confirm-ready"
            );


            confirmText.textContent =
                "TRAVEL AS " +
                avatarName.toUpperCase();


            confirmIcon.textContent =
                "→";

        });

    });


    avatarForm.addEventListener(
        "submit",
        function (event) {

            if (!selectedAvatar) {

                event.preventDefault();

                return;

            }

            // For now let Flask submit normally.
            // We'll add the mountain cutscene
            // after selection works perfectly.

        }
    );

});