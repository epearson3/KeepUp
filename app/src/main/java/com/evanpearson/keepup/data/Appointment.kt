package com.evanpearson.keepup.data

data class Appointment(
    val id: Int,
    val title: String,
    val startsAt: String,
    val location: String,
    val notes: String?
)
