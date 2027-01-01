package com.evanpearson.keepup.data

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// A saved appointment, as the server returns it. The names and types have to
// match the Appointment model in backend/appointment-service/models.py.
//
// data class: a class that only holds data. Kotlin generates equals(),
// toString(), and copy() for it.
// val: read-only, so an appointment can't change after it's loaded.
@Serializable
data class Appointment(
    val id: Int, // picked by the server
    val title: String,
    @SerialName("starts_at")
    val startsAt: String, // "starts_at" in the JSON; text, because JSON has no date type
    val location: String,
    val notes: String? // optional: the "?" means it can be null
)
