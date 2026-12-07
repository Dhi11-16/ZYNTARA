def validate_coordinates(latitude, longitude):
    return -90 <= float(latitude) <= 90 and -180 <= float(longitude) <= 180
