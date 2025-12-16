import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Grid,
  Alert,
  CircularProgress,
} from '@mui/material'
import { useState, useEffect } from 'react'
import { getOrderReservationManagementSystemAPI } from '../../api/generated'
import type { BusinessInfo, UpdateBusinessRequest } from '../../api/generated'

interface Props {
  open: boolean
  business: BusinessInfo
  onClose: () => void
  onUpdated: () => void
}

export default function EditBusinessDialog({ open, business, onClose, onUpdated }: Props) {
  const api = getOrderReservationManagementSystemAPI()

  const [form, setForm] = useState<UpdateBusinessRequest>({
    name: '',
    address: '',
    email: '',
    phoneNumber: '',
    postalCode: '',
    website: '',
    vatCode: '',
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (business) {
      setForm({
        name: business.name,
        address: business.address,
        email: business.email,
        phoneNumber: business.phoneNumber,
        postalCode: business.postalCode ?? '',
        website: business.website ?? '',
        vatCode: business.vatCode ?? '',
      })
    }
    setError(null)
  }, [business])

  const handleChange =
    (field: keyof UpdateBusinessRequest) =>
      (e: React.ChangeEvent<HTMLInputElement>) =>
        setForm(f => ({ ...f, [field]: e.target.value }))

  const handleSubmit = async () => {
    try {
      setLoading(true)
      setError(null)

      await api.updateBusiness(business.id, {
        name: form.name,
        address: form.address,
        email: form.email,
        phoneNumber: form.phoneNumber,
        postalCode: form.postalCode,
        website: form.website,
        vatCode: form.vatCode,
      })

      onClose()
      onUpdated()
    } catch (e: any) {
      setError(e?.message ?? 'Failed to update business')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Edit Business</DialogTitle>

      <DialogContent dividers>
        {error && <Alert severity="error">{error}</Alert>}

        <Grid container spacing={2}>
          <Grid size={{ xs: 12 }}>
            <TextField fullWidth label="Name" value={form.name} onChange={handleChange('name')} />
          </Grid>
          <Grid size={{ xs: 12 }}>
            <TextField fullWidth label="Address" value={form.address} onChange={handleChange('address')} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth label="Email" value={form.email} onChange={handleChange('email')} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth label="Phone" value={form.phoneNumber} onChange={handleChange('phoneNumber')} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth label="Postal Code" value={form.postalCode} onChange={handleChange('postalCode')} />
          </Grid>
          <Grid size={{ xs: 6 }}>
            <TextField fullWidth label="VAT Code" value={form.vatCode} onChange={handleChange('vatCode')} />
          </Grid>
          <Grid size={{ xs: 12 }}>
            <TextField fullWidth label="Website" value={form.website} onChange={handleChange('website')} />
          </Grid>
        </Grid>
      </DialogContent>

      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button variant="contained" onClick={handleSubmit} disabled={loading}>
          {loading ? <CircularProgress size={18} /> : 'Save'}
        </Button>
      </DialogActions>
    </Dialog>
  )
}