// ==================================================
// LINGUAQUEST SIGNUP SYSTEM
// ==================================================


// --------------------------------------------------
// GET PAGE ELEMENTS
// --------------------------------------------------

const signupForm =
    document.getElementById("signup-form");

const nameInput =
    document.getElementById("explorer-name");

const emailInput =
    document.getElementById("email");

const passwordInput =
    document.getElementById("password");

const confirmPasswordInput =
    document.getElementById("confirm-password");


const previewName =
    document.getElementById("preview-name");

const passportId =
    document.getElementById("passport-id");


const nameCheck =
    document.getElementById("name-check");

const nameFeedback =
    document.getElementById("name-feedback");

const emailCheck =
    document.getElementById("email-check");

const emailFeedback =
    document.getElementById("email-feedback");


const lengthRule =
    document.getElementById("length-rule");

const uppercaseRule =
    document.getElementById("uppercase-rule");

const lowercaseRule =
    document.getElementById("lowercase-rule");

const numberRule =
    document.getElementById("number-rule");

const specialRule =
    document.getElementById("special-rule");


const strengthText =
    document.getElementById("strength-text");

const strengthBar =
    document.getElementById("password-strength-bar");


const passwordMatch =
    document.getElementById("password-match");


const readyMessage =
    document.getElementById(
        "passport-ready-message"
    );

const approvedStamp =
    document.getElementById(
        "approved-stamp"
    );

const createButton =
    document.getElementById(
        "create-passport-button"
    );

const buttonText =
    document.getElementById(
        "button-text"
    );

const buttonArrow =
    document.getElementById(
        "button-arrow"
    );

const successOverlay =
    document.getElementById(
        "passport-success-overlay"
    );


const soundToggle =
    document.getElementById(
        "sound-toggle"
    );


let soundEnabled = true;

let approvalSoundPlayed = false;


// ==================================================
// PASSWORD EYE ICONS
// ==================================================

function hiddenEyeIcon() {

    return `
        <svg
            viewBox="0 0 24 24"
            width="20"
            height="20"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
        >

            <path d="M3 3l18 18"></path>

            <path
                d="M10.6 10.6
                a2 2 0 0 0 2.8 2.8">
            </path>

            <path
                d="
                M9.9 4.2
                A10.8 10.8 0 0 1 12 4
                c6.5 0 10 8 10 8
                a17.6 17.6 0 0 1-2.1 3.2
                ">
            </path>

            <path
                d="
                M6.6 6.6
                C3.6 8.5 2 12 2 12
                s3.5 8 10 8
                c1.8 0 3.3-.6 4.6-1.4
                ">
            </path>

        </svg>
    `;

}


function visibleEyeIcon() {

    return `
        <svg
            viewBox="0 0 24 24"
            width="20"
            height="20"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
        >

            <path
                d="
                M2 12
                s3.5-7 10-7
                10 7 10 7
                -3.5 7-10 7
                S2 12 2 12z
                ">
            </path>

            <circle
                cx="12"
                cy="12"
                r="3">
            </circle>

        </svg>
    `;

}


// ==================================================
// EXPLORER NAME VALIDATION
// ==================================================

function checkName() {

    const name =
        nameInput.value.trim();


    const namePattern =
        /^[\p{L}][\p{L} '\-]{1,29}$/u;


    const valid =
        namePattern.test(name);


    if (name.length === 0) {

        nameCheck.textContent = "";

        nameFeedback.textContent =
            "Enter 2–30 letters.";

        nameFeedback.className =
            "field-feedback";

    }

    else if (valid) {

        nameCheck.textContent =
            "✓";

        nameFeedback.textContent =
            "Explorer name ready ✓";

        nameFeedback.className =
            "field-feedback valid-feedback";

    }

    else {

        nameCheck.textContent =
            "✕";

        nameFeedback.textContent =
            "Use 2–30 letters only. Spaces, hyphens and apostrophes are allowed.";

        nameFeedback.className =
            "field-feedback invalid-feedback";

    }


    return valid;
}


// ==================================================
// LIVE EXPLORER PREVIEW
// ==================================================

nameInput.addEventListener(
    "input",
    function () {

        const name =
            nameInput.value.trim();


        if (name.length > 0) {

            previewName.textContent =
                name;


            let cleaned =
                name
                    .replace(
                        /[^\p{L}]/gu,
                        ""
                    )
                    .toUpperCase()
                    .slice(0, 5);


            if (cleaned.length === 0) {

                cleaned =
                    "NEW";

            }


            passportId.textContent =
                "LQ-" +
                cleaned +
                "-???";

        }

        else {

            previewName.textContent =
                "Future Explorer";

            passportId.textContent =
                "LQ-PENDING";

        }


        checkEntireForm();

    }
);


// ==================================================
// EMAIL VALIDATION
// ==================================================

function checkEmail() {

    const email =
        emailInput.value.trim();


    const emailPattern =
        /^[^\s@]+@[^\s@]+\.[^\s@]+$/;


    const valid =
        emailPattern.test(email);


    if (email.length === 0) {

        emailCheck.textContent =
            "";

        emailFeedback.textContent =
            "Enter a valid email address.";

        emailFeedback.className =
            "field-feedback";

    }

    else if (valid) {

        emailCheck.textContent =
            "✓";

        emailFeedback.textContent =
            "Email format valid ✓";

        emailFeedback.className =
            "field-feedback valid-feedback";

    }

    else {

        emailCheck.textContent =
            "✕";

        emailFeedback.textContent =
            "That email format does not look correct.";

        emailFeedback.className =
            "field-feedback invalid-feedback";

    }


    return valid;
}


emailInput.addEventListener(
    "input",
    function () {

        checkEntireForm();

    }
);


// ==================================================
// SHOW / HIDE PASSWORD
// ==================================================

document
    .getElementById(
        "toggle-password"
    )
    .addEventListener(
        "click",
        function () {

            togglePasswordVisibility(
                passwordInput,
                this
            );

        }
    );


document
    .getElementById(
        "toggle-confirm-password"
    )
    .addEventListener(
        "click",
        function () {

            togglePasswordVisibility(
                confirmPasswordInput,
                this
            );

        }
    );


function togglePasswordVisibility(
    input,
    button
) {

    if (input.type === "password") {

        // Password becomes visible

        input.type =
            "text";


        button.innerHTML =
            visibleEyeIcon();


        button.classList.add(
            "password-visible"
        );


        button.setAttribute(
            "aria-label",
            "Hide password"
        );

    }

    else {

        // Password becomes hidden

        input.type =
            "password";


        button.innerHTML =
            hiddenEyeIcon();


        button.classList.remove(
            "password-visible"
        );


        button.setAttribute(
            "aria-label",
            "Show password"
        );

    }

}


// ==================================================
// PASSWORD REQUIREMENT CHECK
// ==================================================

function checkPassword() {

    const password =
        passwordInput.value;


    const rules = {

        length:
            password.length >= 8,

        uppercase:
            /[A-Z]/.test(password),

        lowercase:
            /[a-z]/.test(password),

        number:
            /[0-9]/.test(password),

        special:
            /[!@#$%^&*]/.test(password)

    };


    updateRule(
        lengthRule,
        rules.length,
        "8 or more characters"
    );


    updateRule(
        uppercaseRule,
        rules.uppercase,
        "Uppercase letter"
    );


    updateRule(
        lowercaseRule,
        rules.lowercase,
        "Lowercase letter"
    );


    updateRule(
        numberRule,
        rules.number,
        "Number"
    );


    updateRule(
        specialRule,
        rules.special,
        "Special character (! @ # $ % ^ & *)"
    );


    const completedRules =
        Object
            .values(rules)
            .filter(Boolean)
            .length;


    updateStrength(
        completedRules
    );


    return (
        completedRules === 5
    );
}


passwordInput.addEventListener(
    "input",
    function () {

        checkEntireForm();

    }
);


// ==================================================
// PASSWORD RULE DESIGN
// ==================================================

function updateRule(
    element,
    valid,
    text
) {

    if (valid) {

        element.classList.add(
            "valid"
        );


        element.innerHTML =
            "✓ " + text;

    }

    else {

        element.classList.remove(
            "valid"
        );


        element.innerHTML =
            "● " + text;

    }

}


// ==================================================
// PASSWORD STRENGTH
// ==================================================

function updateStrength(score) {

    const percentage =
        score * 20;


    strengthBar.style.width =
        percentage + "%";


    if (score === 0) {

        strengthText.textContent =
            "Not Started";


        strengthBar.className =
            "password-strength-bar";

    }

    else if (score <= 2) {

        strengthText.textContent =
            "Weak";


        strengthBar.className =
            "password-strength-bar weak-strength";

    }

    else if (score <= 4) {

        strengthText.textContent =
            "Good";


        strengthBar.className =
            "password-strength-bar good-strength";

    }

    else {

        strengthText.textContent =
            "Strong ✓";


        strengthBar.className =
            "password-strength-bar strong-strength";

    }

}


// ==================================================
// CONFIRM PASSWORD
// ==================================================

function checkPasswordsMatch() {

    const confirmPassword =
        confirmPasswordInput.value;


    if (
        confirmPassword.length === 0
    ) {

        passwordMatch.textContent =
            "Waiting for confirmation...";


        passwordMatch.className =
            "password-match";


        return false;

    }


    if (
        passwordInput.value ===
        confirmPassword
    ) {

        passwordMatch.textContent =
            "✓ Passwords match";


        passwordMatch.className =
            "password-match match-success";


        return true;

    }


    passwordMatch.textContent =
        "✕ Passwords do not match";


    passwordMatch.className =
        "password-match match-error";


    return false;
}


confirmPasswordInput.addEventListener(
    "input",
    function () {

        checkEntireForm();

    }
);


// ==================================================
// CHECK WHOLE FORM
// ==================================================

function checkEntireForm() {

    const nameValid =
        checkName();


    const emailValid =
        checkEmail();


    const passwordValid =
        checkPassword();


    const passwordsMatch =
        checkPasswordsMatch();


    const everythingValid =
        nameValid &&
        emailValid &&
        passwordValid &&
        passwordsMatch;


    if (everythingValid) {

        unlockPassport();

    }

    else {

        lockPassport();

    }


    return everythingValid;
}


// ==================================================
// UNLOCK PASSPORT
// ==================================================

function unlockPassport() {

    createButton.disabled =
        false;


    createButton.classList.remove(
        "locked-button"
    );


    createButton.classList.add(
        "unlocked-button"
    );


    buttonText.textContent =
        "CREATE MY PASSPORT";


    buttonArrow.textContent =
        "→";


    readyMessage.classList.add(
        "ready"
    );


    readyMessage.innerHTML =
        "✓ Explorer details approved. Your passport is ready to be created.";


    approvedStamp.classList.add(
        "show-approved"
    );


    if (!approvalSoundPlayed) {

        playApprovalSound();

        approvalSoundPlayed =
            true;

    }

}


// ==================================================
// LOCK PASSPORT
// ==================================================

function lockPassport() {

    createButton.disabled =
        true;


    createButton.classList.add(
        "locked-button"
    );


    createButton.classList.remove(
        "unlocked-button"
    );


    buttonText.textContent =
        "PASSPORT LOCKED";


    buttonArrow.textContent =
        "🔒";


    readyMessage.classList.remove(
        "ready"
    );


    readyMessage.innerHTML =
        "🛂 Complete your explorer information to unlock your passport.";


    approvedStamp.classList.remove(
        "show-approved"
    );


    approvalSoundPlayed =
        false;

}


// ==================================================
// CREATE PASSPORT ANIMATION
// ==================================================

signupForm.addEventListener(
    "submit",
    function (event) {

        event.preventDefault();


        if (!checkEntireForm()) {

            return;

        }


        createButton.disabled =
            true;


        buttonText.textContent =
            "CREATING PASSPORT...";


        buttonArrow.textContent =
            "✦";


        successOverlay.classList.add(
            "show-success-overlay"
        );


        playCreateSound();


        setTimeout(
            function () {

                signupForm.submit();

            },
            1200
        );

    }
);


// ==================================================
// SUBTLE SOUND SYSTEM
// ==================================================

function playTone(
    frequency,
    start,
    duration
) {

    if (!soundEnabled) {

        return;

    }


    try {

        const AudioContext =
            window.AudioContext ||
            window.webkitAudioContext;


        const context =
            new AudioContext();


        const oscillator =
            context.createOscillator();


        const gain =
            context.createGain();


        oscillator.type =
            "sine";


        oscillator.frequency.value =
            frequency;


        gain.gain.setValueAtTime(
            0.035,
            context.currentTime + start
        );


        gain.gain.exponentialRampToValueAtTime(
            0.001,
            context.currentTime +
            start +
            duration
        );


        oscillator.connect(
            gain
        );


        gain.connect(
            context.destination
        );


        oscillator.start(
            context.currentTime +
            start
        );


        oscillator.stop(
            context.currentTime +
            start +
            duration
        );

    }

    catch (error) {

        // If browser blocks sound,
        // signup still works.

    }

}


function playApprovalSound() {

    playTone(
        650,
        0,
        0.18
    );


    playTone(
        850,
        0.11,
        0.22
    );

}


function playCreateSound() {

    playTone(
        550,
        0,
        0.18
    );


    playTone(
        720,
        0.10,
        0.18
    );


    playTone(
        950,
        0.20,
        0.25
    );

}


// ==================================================
// SOUND ON / OFF
// ==================================================

soundToggle.addEventListener(
    "click",
    function () {

        soundEnabled =
            !soundEnabled;


        if (soundEnabled) {

            soundToggle.textContent =
                "🔊";


            soundToggle.title =
                "Sound on";

        }

        else {

            soundToggle.textContent =
                "🔇";


            soundToggle.title =
                "Sound off";

        }

    }
);


// ==================================================
// SMALL FLOATING BACKGROUND EFFECT
// PASSPORT CARD DOES NOT MOVE
// ==================================================

document.addEventListener(
    "mousemove",
    function (event) {

        const mouseX =
            event.clientX /
            window.innerWidth -
            0.5;


        const mouseY =
            event.clientY /
            window.innerHeight -
            0.5;


        document
            .querySelectorAll(
                ".mouse-float"
            )
            .forEach(
                function (item) {

                    const speed =
                        Number(
                            item.dataset.speed
                        );


                    item.style.transform =
                        `translate(
                            ${mouseX * speed}px,
                            ${mouseY * speed}px
                        )`;

                }
            );

    }
);


// ==================================================
// INITIAL PAGE STATE
// ==================================================

document
    .getElementById(
        "toggle-password"
    )
    .innerHTML =
        hiddenEyeIcon();


document
    .getElementById(
        "toggle-confirm-password"
    )
    .innerHTML =
        hiddenEyeIcon();


lockPassport();