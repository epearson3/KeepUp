package com.evanpearson.keepup.data

import retrofit2.http.GET

// The calls the app can make to the appointment service. This only describes
// them; Retrofit generates the code that sends the requests.
interface AppointmentApi {

    // Sends GET /appointments, the endpoint in backend/appointment-service/main.py.
    // The path has no leading "/" because the base URL will end with one.
    // suspend: waits for the reply without freezing the screen.
    @GET("appointments")
    suspend fun getAppointments(): List<Appointment>
}

