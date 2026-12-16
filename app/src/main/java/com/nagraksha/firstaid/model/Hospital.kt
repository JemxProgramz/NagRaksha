package com.nagraksha.firstaid.model

import com.google.gson.annotations.SerializedName
import java.io.Serializable

/**
 * Hospital data model loaded from hospitals.json
 * Only verified entries (phone-confirmed ASV stock) are included.
 */
data class Hospital(
    val id: String,
    val name: String,
    @SerializedName("type") val hospitalType: String,
    val address: String,
    val phone: String,
    val coordinates: Coordinates,
    @SerializedName("hasAntiSnakeVenom") val hasAntiSnakeVenom: Boolean,
    @SerializedName("asvConfirmedBy") val asvConfirmedBy: String,
    @SerializedName("asvConfirmedDate") val asvConfirmedDate: String,
    @SerializedName("asvStock") val asvStock: String,
    val hours: String,
    val notes: String,
    val phoneVerified: Boolean = false
) : Serializable {

    data class Coordinates(
        val lat: Double,
        val lng: Double
    )

    /** Returns true if this hospital has confirmed ASV stock */
    fun hasASV(): Boolean = hasAntiSnakeVenom

    /** Formatted phone for tel: intent */
    fun phoneUri(): String = "tel:${phone.replace(" ", "").replace("-", "")}"

    /** Formatted address for maps intent */
    fun mapsUri(): String = "geo:${coordinates.lat},${coordinates.lng}?q=${name.replace(" ", "+")}"
}

data class HospitalList(
    val version: String,
    val lastUpdated: String,
    val district: String,
    val state: String,
    val verifiedBy: String,
    val hospitals: List<Hospital>
) {
    /** Returns only hospitals with confirmed ASV stock */
    fun verifiedHospitals(): List<Hospital> = hospitals.filter {
        it.phoneVerified && it.hasASV() && !it.asvConfirmedDate.isNullOrBlank() &&
            !it.asvConfirmedBy.isNullOrBlank() && !it.phone.isNullOrBlank()
    }
}
