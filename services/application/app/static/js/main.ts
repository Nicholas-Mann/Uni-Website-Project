function toggle_vid_safe() {
    let vid = <HTMLVideoElement>document.getElementById("cover-vid");
    let btn = document.getElementById("vid-control");
    if (vid && btn) {
        if (vid.paused) {
            vid.play();
            btn.innerHTML = "<i class='bi bi-pause-circle-fill'></i>";
        } else {
            vid.pause();
            btn.innerHTML = "<i class='bi bi-play-circle-fill'></i>";
        }
    }
}
