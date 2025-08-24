function toggle_vid() {
    var vid = document.getElementById("cover-vid");
    var btn = document.getElementById("vid-control");
    if (vid.paused) {
        vid.play();
        btn.innerHTML = "<i class='bi bi-pause-circle-fill'></i>";
    } else {
        vid.pause();
        btn.innerHTML = "<i class='bi bi-play-circle-fill'></i>";
    }
}

// $(window).on('load', function(){
//     $('#v-pills-tab button[data-bs-toggle="pill"]').on('shown.bs.tab', function(e) {
//         localStorage.setItem('activeTab', $(e.target).attr('data-bs-target'));
//     });
//     var activeTab = localStorage.getItem('activeTab');
//     if(activeTab){
//         const tab = $('#v-pills-tab button[data-bs-target="' + activeTab + '"]');
//         tab.trigger('click');
//     }
// });

var click_counter = 0;
let currentFacility = 0;
const weekdays = ["sun", "mon", "tue", "wed", "thurs", "fri", "sat"];
const monthLengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function calcDate() {
    const today = new Date();
    const options = { weekday: 'short', day: 'numeric', month: 'short' };
    var numOfDays = monthLengths[today.getMonth()];

    for (var i = 0; i < weekdays.length; i++) {
        const date = new Date(today);
        var diff = i - date.getDay();
        if (weekdays[i] === 'sun') {
            diff = diff + 7;
        }

        if (diff > numOfDays) {
            var temp = diff - numOfDays;
            data.setDate(0 + temp, date.getMonth() + 1);
        }
        else {
            date.setDate(date.getDate() + diff);
        }
        const formattedDate = date.toLocaleDateString('en-GB', options);
        document.getElementById(weekdays[i]).innerHTML = formattedDate;
    }
}

document.addEventListener("DOMContentLoaded", function () {
    calcDate();
    //document.getElementById("Facility:0").click();
});

function nextWeek() {
    click_counter++;
    const today = new Date();
    const regexChrome = /^(\w+),\s(\d+)\s(\w+)$/;
    const regexSafari = /^(\w+)\s(\d+)\s(\w+)$/;
    const rightButton = document.getElementById("right-btn");
    const leftButton = document.getElementById("left-btn");

    for (var i = 0; i < weekdays.length; i++) {
        var text = document.getElementById(weekdays[i]).textContent;
        if(regexChrome.exec(text) == null) {
            var match = regexSafari.exec(text);
        }
        else {
            var match = regexChrome.exec(text);
        }

        var dayOfWeek = match[1];
        var day = parseInt(match[2]);
        var month = match[3];
        var monthInt = months.indexOf(month);

        if (day + 7 > monthLengths[monthInt]) {
            day = day + 7 - monthLengths[monthInt];
            if (monthInt === 11) {
                monthInt = 0;
            }
            else {
                monthInt++;
            }
            month = months[monthInt];
        }
        else {
            day = day + 7;
        }

        var dateString = `${dayOfWeek}, ${day} ${month}`;
        document.getElementById(weekdays[i]).innerHTML = dateString;

        var futureDate = new Date(`${month} ${day}, ${today.getFullYear()}`);
        var timeDiff = futureDate.getTime() - today.getTime();
        var diffDays = timeDiff / (1000 * 3600 * 24);
        if (diffDays > 14) {
            rightButton.classList.add("disabled");
        } else {
            rightButton.classList.remove("disabled");
        }
    }

    getBookingData(currentFacility);

    leftButton.classList.remove("disabled");
}

function prevWeek() {
    click_counter--;
    const today = new Date();
    const regexChrome = /^(\w+),\s(\d+)\s(\w+)$/;
    const regexSafari = /^(\w+)\s(\d+)\s(\w+)$/;
    const rightButton = document.getElementById("right-btn");
    const leftButton = document.getElementById("left-btn");

    for (var i = 0; i < weekdays.length; i++) {
        var text = document.getElementById(weekdays[i]).textContent;
        if(regexChrome.exec(text) == null) {
            var match = regexSafari.exec(text);
        }
        else {
            var match = regexChrome.exec(text);
        }

        var dayOfWeek = match[1];
        var day = parseInt(match[2]);
        var month = match[3];
        var monthInt = months.indexOf(month);

        if (day - 7 <= 0) {
            if (monthInt === 0) {
                monthInt = 11;
            }
            else {
                monthInt--;
            }
            day = (day - 7) + monthLengths[monthInt];
            month = months[monthInt];
        }
        else {
            day = day - 7;
        }
        var dateString = `${dayOfWeek}, ${day} ${month}`;
        document.getElementById(weekdays[i]).innerHTML = dateString;

        if (click_counter === 0) {
            leftButton.classList.add("disabled");
        }
        else {
            leftButton.classList.remove("disabled");
        }
    }

    getBookingData(currentFacility);

    rightButton.classList.remove("disabled");
}

function highlightButton(buttonId) {
    var buttons = document.querySelectorAll(".navbar button");
    buttons.forEach(function (button) {
        if (button.id === buttonId) {
            button.classList.add("active");
        } else {
            button.classList.remove("active");
        }
    });
}

function getBookingData(facilityID) {
    currentFacility = facilityID;
    // Get the date
    const regexChrome = /^(\w+),\s(\d+)\s(\w+)$/;
    const regexSafari = /^(\w+)\s(\d+)\s(\w+)$/;
    var text = document.getElementById('mon').textContent;
    if(regexChrome.exec(text) == null) {
        var match = regexSafari.exec(text);
    }
    else {
        var match = regexChrome.exec(text);
    }
    var day = parseInt(match[2]);
    var month = match[3];
    var monthInt = months.indexOf(month);
    if (day < 10) {
        day = "0" + day;
    }
    var year
    var today = new Date();
    if (monthInt === 0 && today.getMonth() === 11) {
        year = today.getFullYear() + 1;
    } else {
        year = today.getFullYear();
    }
    monthInt++;
    if (monthInt < 10) {
        monthInt = "0" + monthInt;
    }
    var dateIso = year + "-" + monthInt + "-" + day;
    // Request the data
    var jsonData = JSON.stringify({
        "facility_id": facilityID,
        "date": dateIso
    });

    let headers = new Headers();
    headers.append('Content-Type', 'application/json');
    headers.append('Access-Control-Allow-Origin', '*')
    headers.append('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
    headers.append('Access-Control-Allow-Headers', 'Content-Type, Access-Control-Allow-Headers, Authorization')
    headers.append('Access-Control-Allow-Credentials', 'true')

    fetch('/show-booking-availability', {
        method: "POST",
        body: jsonData,
        headers: {"Content-Type": "application/json"}
    })
    .then(response => response.json())
    .then(json => showTable(json));
}

function showTable(data) {
    console.log(data);
    let table = document.getElementById("tableContents");

    let tableContents = "";

    for (let y = 0; y < data["slot_count"]; y++) {
        tableContents += "<tr>";

        for (let x = 0; x < data["table"].length; x++) {
            let slot = data["table"][x][y]

            if (slot.tag === "Label") {
                tableContents += "<td>";
                tableContents += slot.start_time.substring(0, 5) + "</td>";
            } else if (slot.tag === "Unavailable") {
                tableContents += "<td><button style='background-color: #c9c9c9 ' class=\"button\" " +
                    "onclick=\"tableButton(" + slot.id + ");\"> ";
                tableContents += slot.tag + "</button></td>";
            } else if (slot.tag === "General Use") {
                tableContents += "<td><button style='background-color: " + slot.colour + "' class=\"button\" " +
                    "onclick=\"tableButton(" + slot.id + ");\"> ";
                tableContents += slot.booked + " / " + slot.capacity + "</button></td>";
            } else if (slot.tag === "Event") {
                tableContents += "<td><button style='background-color: " + slot.colour + "' class=\"button\" " +
                    "onclick=\"tableButton(" + slot.id + ");\"> ";
                tableContents += slot.event_name + "<br>";
                tableContents += slot.booked + " / " + slot.capacity + "</button></td>";
            } else if (slot.tag === "Booked") {
                tableContents += "<td><button style='background-color: cadetblue' class=\"button\" " +
                    "onclick=\"tableButton(" + slot.id + ");\"> ";
                tableContents += "Booked </button></td>";
            } else if (slot.tag === "Skip") {

            } else {
                tableContents += "<td><button class=\"button\" " +
                    "onclick=\"tableButton(" + slot.id + ");\"> ";
                tableContents += slot.tag + "</button></td>";
            }
        }
        tableContents += "</tr>";
    }

    table.innerHTML = tableContents;
}

function tableButton(id){
    console.log(id);

    var jsonData = JSON.stringify({
        "booking_slot_id": id,
    });

    let headers = new Headers();
    headers.append('Content-Type', 'application/json');
    headers.append('Access-Control-Allow-Origin', '*')
    headers.append('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
    headers.append('Access-Control-Allow-Headers', 'Content-Type, Access-Control-Allow-Headers, Authorization')
    headers.append('Access-Control-Allow-Credentials', 'true')

    fetch('/create-booking', {
        method: "POST",
        body: jsonData,
        headers: {"Content-Type": "application/json"}
    })
    .then(response => response.json())
    .then(json => bookingCallBack(json));
}


function bookingCallBack(data) {
    console.log(data);

    getBookingData(currentFacility);
}
