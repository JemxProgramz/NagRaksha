package com.nagraksha.firstaid.model

import com.google.gson.Gson
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class HospitalListTest {
    private val directory = Gson().fromJson(
        """
        {
            "verifiedBy": "Pending phone verification",
            "hospitals": [{
                "id": "pending",
                "phone": "555",
                "hasAntiSnakeVenom": true,
                "asvConfirmedBy": "Test",
                "asvConfirmedDate": "2026-12-15"
            }]
        }
        """, HospitalList::class.java
    )

    @Test
    fun `stock flag and date alone do not verify a legacy entry`() {
        assertTrue(directory.verifiedHospitals().isEmpty())
    }

    @Test
    fun `only explicitly checked stock with contact and confirmation details appears`() {
        val verified = directory.hospitals.single().copy(
            id = "verified", name = "Test", hospitalType = "Test", address = "Test",
            coordinates = Hospital.Coordinates(0.0, 0.0), asvStock = "", hours = "", notes = "",
            phoneVerified = true
        )
        val mixed = directory.copy(
            version = "1", lastUpdated = "2026-12-15", district = "Test", state = "Test", verifiedBy = "Test",
            hospitals = listOf(
                verified, verified.copy(phone = ""), verified.copy(asvConfirmedDate = ""),
                verified.copy(asvConfirmedBy = ""), verified.copy(hasAntiSnakeVenom = false)
            )
        )
        assertEquals(listOf(verified), mixed.verifiedHospitals())
    }
}
