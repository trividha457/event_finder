navigator.geolocation.getCurrentPosition(
  function(pos) {
    const lat = pos.coords.latitude;
    const lng = pos.coords.longitude;
    console.log("User location:", lat, lng);
  },
  function(err) {
    console.warn("Could not get location:", err.message);
  }
);