package com.nagraksha.firstaid.model

import org.junit.Assert.*
import org.junit.Test

class HandoverDataTest {
    @Test
    fun `clear invalidates pending updates even before recomposition`() {
        val case = com.nagraksha.firstaid.CurrentCase()
        val pending = case.generation
        case.update(pending) { it.copy(symptoms = setOf(Symptom.BLEEDING)) }
        case.clear()
        assertFalse(case.update(pending) { it.copy(biteTimeMillis = 123L) })
        assertEquals(HandoverData.empty(), case.data)
        assertTrue(case.update(case.generation) { it.copy(biteTimeMillis = 42L) })
    }


    @Test
    fun `new cases have no assumed bite time`() {
        val data = HandoverData.empty()
        assertNull(data.biteTimeMillis)
        assertEquals("Unknown", data.formattedBiteTime())
    }

    @Test
    fun `formatted bite time shows just now for recent`() {
        val data = HandoverData(biteTimeMillis = System.currentTimeMillis() - 30_000) // 30 seconds ago
        assertEquals("Just now", data.formattedBiteTime())
    }

    @Test
    fun `formatted bite time shows minutes`() {
        val data = HandoverData(biteTimeMillis = System.currentTimeMillis() - 5 * 60 * 1000) // 5 minutes ago
        assertEquals("5m ago", data.formattedBiteTime())
    }

    @Test
    fun `formatted bite time shows hours and minutes`() {
        val data = HandoverData(biteTimeMillis = System.currentTimeMillis() - 90 * 60 * 1000) // 1h 30m ago
        assertEquals("1h 30m ago", data.formattedBiteTime())
    }

    @Test
    fun `hasUrgentSymptoms returns true for drooping eyelids`() {
        val data = HandoverData(symptoms = setOf(Symptom.DROOPING_EYELIDS))
        assertTrue(data.hasUrgentSymptoms())
    }

    @Test
    fun `hasUrgentSymptoms returns true for bleeding`() {
        val data = HandoverData(symptoms = setOf(Symptom.BLEEDING))
        assertTrue(data.hasUrgentSymptoms())
    }

    @Test
    fun `hasUrgentSymptoms returns true for trouble breathing`() {
        val data = HandoverData(symptoms = setOf(Symptom.TROUBLE_BREATHING))
        assertTrue(data.hasUrgentSymptoms())
    }

    @Test
    fun `hasUrgentSymptoms returns true for spreading swelling`() {
        val data = HandoverData(symptoms = setOf(Symptom.SPREADING_SWELLING))
        assertTrue(data.hasUrgentSymptoms())
    }

    @Test
    fun `hasUrgentSymptoms returns false for nausea only`() {
        val data = HandoverData(symptoms = setOf(Symptom.NAUSEA))
        assertFalse(data.hasUrgentSymptoms())
    }

    @Test
    fun `hasUrgentSymptoms returns false for blurred vision only`() {
        val data = HandoverData(symptoms = setOf(Symptom.BLURRED_VISION))
        assertFalse(data.hasUrgentSymptoms())
    }

    @Test
    fun `hasUrgentSymptoms returns false for empty symptoms`() {
        val data = HandoverData.empty()
        assertFalse(data.hasUrgentSymptoms())
    }

    @Test
    fun `symptom enum has all required urgent symptoms`() {
        val urgentSymptoms = setOf(
            Symptom.DROOPING_EYELIDS,
            Symptom.BLEEDING,
            Symptom.TROUBLE_BREATHING,
            Symptom.SPREADING_SWELLING
        )
        assertEquals(urgentSymptoms, Symptom.entries.filter { it.urgent }.toSet())
    }
}
