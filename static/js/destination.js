document.addEventListener(
    "DOMContentLoaded",
    function () {

        const globeContainer =
            document.getElementById(
                "linguaquest-globe"
            );


        /* ==========================================
           JAPAN DATA
        ========================================== */

        const japan = {

            country: "Japan",

            nativeName: "日本",

            code: "JPN",

            flag: "🇯🇵",

            language: "Japanese",

            languageNative: "日本語",

            difficulty: "Hard",

            stars: "★★★★☆",

            speakers: "125 Million+",

            status: "Unexplored",

            culture:
                "Japan blends ancient traditions with modern life, from temples and seasonal festivals to food, technology and everyday etiquette.",

            why:
                "Learn useful beginner Japanese for real travel situations while understanding how simple sentences are formed and used.",

            lat: 36.2048,

            lng: 138.2529,

            color: "#ff5d68"
        };


        /* ==========================================
           CREATE GLOBE
        ========================================== */

        const world =
            Globe()(globeContainer);


        world
            .width(
                globeContainer.clientWidth
            )

            .height(
                globeContainer.clientHeight
            )

            .globeImageUrl(
                "https://unpkg.com/three-globe/example/img/earth-blue-marble.jpg"
            )

            .bumpImageUrl(
                "https://unpkg.com/three-globe/example/img/earth-topology.png"
            )

            .backgroundColor(
                "rgba(0,0,0,0)"
            )

            .showAtmosphere(true)

            .atmosphereColor(
                "#72e8ff"
            )

            .atmosphereAltitude(
                0.10
            );


        /* ==========================================
           JAPAN PIN
        ========================================== */

        world
            .pointsData([
                japan
            ])

            .pointLat(
                function (place) {
                    return place.lat;
                }
            )

            .pointLng(
                function (place) {
                    return place.lng;
                }
            )

            .pointAltitude(
                0.055
            )

            .pointRadius(
                0.45
            )

            .pointColor(
                function (place) {
                    return place.color;
                }
            )

            .pointResolution(
                24
            )

            .pointLabel(
                function () {

                    return `
                        <div
                            style="
                                padding: 9px 13px;
                                border-radius: 7px;
                                background: rgba(4,21,29,0.96);
                                border: 1px solid #66e7ff;
                                color: white;
                                font-family: Arial, sans-serif;
                                font-size: 12px;
                                box-shadow:
                                    0 0 15px
                                    rgba(102,231,255,0.25);
                            "
                        >

                            🇯🇵 Japan

                            <br>

                            <span
                                style="
                                    color: #77dff0;
                                    font-size: 10px;
                                "
                            >
                                Japanese • Hard
                            </span>

                        </div>
                    `;

                }
            )

            .onPointClick(
                function () {

                    selectJapan();

                }
            );


        /* ==========================================
           START POSITION
        ========================================== */

        let currentLat = 20;

        let currentLng = 70;

        let targetLat = currentLat;

        let targetLng = currentLng;


        world.pointOfView(
            {
                lat: currentLat,
                lng: currentLng,
                altitude: 2
            },
            0
        );


        /* ==========================================
           DISABLE NORMAL DRAG ROTATION
        ========================================== */

        const controls =
            world.controls();


        controls.autoRotate =
            false;


        controls.enableRotate =
            false;


        controls.enablePan =
            false;


        controls.enableZoom =
            true;


        controls.enableDamping =
            true;


        /* ==========================================
           CURSOR CONTROL
        ========================================== */

        globeContainer.addEventListener(
            "mousemove",
            function (event) {


                const rect =
                    globeContainer.getBoundingClientRect();


                const mouseX =
                    (
                        event.clientX -
                        rect.left
                    ) /
                    rect.width;


                const mouseY =
                    (
                        event.clientY -
                        rect.top
                    ) /
                    rect.height;


                const horizontal =
                    mouseX - 0.5;


                const vertical =
                    mouseY - 0.5;


                targetLng +=
                    horizontal * 3.2;


                targetLat -=
                    vertical * 1.7;


                targetLat =
                    Math.max(
                        -70,
                        Math.min(
                            70,
                            targetLat
                        )
                    );


                if (
                    targetLng > 180
                ) {

                    targetLng -= 360;

                }


                if (
                    targetLng < -180
                ) {

                    targetLng += 360;

                }

            }
        );


        /* ==========================================
           SMOOTH GLOBE MOVEMENT
        ========================================== */

        function animateGlobe() {


            currentLat +=
                (
                    targetLat -
                    currentLat
                ) * 0.06;


            currentLng +=
                (
                    targetLng -
                    currentLng
                ) * 0.06;


            world.pointOfView(
                {
                    lat: currentLat,
                    lng: currentLng,
                    altitude: 2
                },
                0
            );


            requestAnimationFrame(
                animateGlobe
            );

        }


        animateGlobe();


        /* ==========================================
           SELECT JAPAN
        ========================================== */

        function selectJapan() {


            /* Focus toward Japan */

            targetLat =
                japan.lat;


            targetLng =
                japan.lng;


            /* ======================================
               JAPAN IMAGE
            ====================================== */

            const image =
                document.getElementById(
                    "destination-country-image"
                );


            const placeholder =
                document.getElementById(
                    "destination-photo-placeholder"
                );


            const photoBox =
                document.querySelector(
                    ".destination-c-photo-box"
                );


            if (image) {

                image.classList.add(
                    "visible"
                );

            }


            if (placeholder) {

                placeholder.style.display =
                    "none";

            }


            if (photoBox) {

                photoBox.classList.add(
                    "active"
                );

            }


            /* ======================================
               COUNTRY DETAILS
            ====================================== */

            document.getElementById(
                "destination-flag"
            ).textContent =
                japan.flag;


            document.getElementById(
                "destination-country-name"
            ).textContent =
                japan.country;


            document.getElementById(
                "destination-native-name"
            ).textContent =
                japan.nativeName;


            document.getElementById(
                "destination-country-code"
            ).textContent =
                japan.code;


            document.getElementById(
                "destination-language"
            ).textContent =
                japan.language;


            document.getElementById(
                "destination-language-native"
            ).textContent =
                japan.languageNative;


            document.getElementById(
                "destination-difficulty"
            ).textContent =
                japan.difficulty;


            document.getElementById(
                "destination-stars"
            ).textContent =
                japan.stars;


            document.getElementById(
                "destination-speakers"
            ).textContent =
                japan.speakers;


            document.getElementById(
                "destination-status"
            ).textContent =
                japan.status;


            document.getElementById(
                "destination-culture"
            ).textContent =
                japan.culture;


            document.getElementById(
                "destination-why-title"
            ).textContent =
                "WHY LEARN JAPANESE?";


            document.getElementById(
                "destination-why"
            ).textContent =
                japan.why;


            /* ======================================
               UNLOCK JAPAN BUTTON
            ====================================== */

            const button =
                document.getElementById(
                    "begin-destination-button"
                );


            button.disabled =
                false;


            button.classList.remove(
                "destination-c-begin-locked"
            );


            button.classList.add(
                "destination-c-begin-ready"
            );


            document.getElementById(
                "destination-button-text"
            ).textContent =
                "BEGIN JAPAN ADVENTURE";


            document.getElementById(
                "destination-button-icon"
            ).textContent =
                "→";


            /* ======================================
               OPEN JAPAN JOURNEY
            ====================================== */

            button.onclick =
                function () {

                    window.location.href =
                        "/japan";

                };

        }


        /* ==========================================
           RESIZE
        ========================================== */

        window.addEventListener(
            "resize",
            function () {


                world
                    .width(
                        globeContainer.clientWidth
                    )

                    .height(
                        globeContainer.clientHeight
                    );


            }
        );


    }
);