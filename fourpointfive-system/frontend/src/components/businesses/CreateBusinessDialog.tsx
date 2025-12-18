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
  Autocomplete,
} from '@mui/material'
import { useEffect, useState } from 'react'
import { getOrderReservationManagementSystemAPI } from '../../api/generated'
import type { CreateBusinessRequest, Employee } from '../../api/generated'

interface Props {
  open: boolean
  onClose: () => void
  onCreated: () => void
}

export default function CreateBusinessDialog({ open, onClose, onCreated }: Props) {
  const api = getOrderReservationManagementSystemAPI()

  const [form, setForm] = useState<CreateBusinessRequest>({
    name: '',
    address: '',
    email: '',
    phoneNumber: '',
    country: '',
    companyCode: '',
    ownerId: '',
    website: '',
    vatCode: '',
    postalCode: '',
  })

  const [employees, setEmployees] = useState<Employee[]>([])
  const [loadingEmployees, setLoadingEmployees] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!open) return
    setError(null)

    const loadEmployees = async () => {
      try {
        setLoadingEmployees(true)
        const resp = await api.listEmployees({ role: 'owner' })
        setEmployees(resp.data.items ?? [])
      } catch {
        setError('Failed to load employees')
      } finally {
        setLoadingEmployees(false)
      }
    }

    loadEmployees()
  }, [open])

  const handleChange =
    (field: keyof CreateBusinessRequest) =>
    (e: React.ChangeEvent<HTMLInputElement>) =>
      setForm(prev => ({ ...prev, [field]: e.target.value }))

  const handleSubmit = async () => {
    try {
      setLoading(true)
      setError(null)

      const payload: CreateBusinessRequest = {
        name: form.name,
        address: form.address,
        email: form.email,
        phoneNumber: form.phoneNumber,
        country: form.country,
        companyCode: form.companyCode,
        ownerId: form.ownerId,
        ...(form.website && { website: form.website }),
        ...(form.vatCode && { vatCode: form.vatCode }),
        ...(form.postalCode && { postalCode: form.postalCode }),
      }

      await api.createBusiness(payload)
      onClose()
      onCreated()
    } catch (e: any) {
      setError(e?.message ?? 'Failed to create business')
    } finally {
      setLoading(false)
    }
  }

  const isValid =
    form.name &&
    form.address &&
    form.email &&
    form.phoneNumber &&
    form.country &&
    form.companyCode &&
    form.ownerId

return (
  <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
    <DialogTitle>Create Business</DialogTitle>

    <DialogContent dividers>
      {error && <Alert severity="error">{error}</Alert>}

      <Grid container spacing={2}>
        <Grid size={{ xs: 12 }}>
          <TextField label="Business Name" fullWidth value={form.name} onChange={handleChange('name')} required />
        </Grid>
        <Grid size={{ xs: 12 }}>
          <TextField label="Address" fullWidth value={form.address} onChange={handleChange('address')} required />
        </Grid>
        <Grid size={{ xs: 6 }}>
          <TextField label="Email" fullWidth value={form.email} onChange={handleChange('email')} required />
        </Grid>
        <Grid size={{ xs: 6 }}>
          <TextField label="Phone" fullWidth value={form.phoneNumber} onChange={handleChange('phoneNumber')} required />
        </Grid>
        <Grid size={{ xs: 6 }}>
          <TextField label="Country" fullWidth value={form.country} onChange={handleChange('country')} required />
        </Grid>
        <Grid size={{ xs: 6 }}>
          <TextField label="Company Code" fullWidth value={form.companyCode} onChange={handleChange('companyCode')} required />
        </Grid>
        <Grid size={{ xs: 6 }}>
          <TextField label="Postal Code" fullWidth value={form.postalCode} onChange={handleChange('postalCode')} />
        </Grid>
        <Grid size={{ xs: 6 }}>
          <TextField label="VAT Code" fullWidth value={form.vatCode} onChange={handleChange('vatCode')} />
        </Grid>
        <Grid size={{ xs: 12 }}>
          <TextField label="Website" fullWidth value={form.website} onChange={handleChange('website')} />
        </Grid>
        <Grid size={{ xs: 12 }}>
          <Autocomplete
            options={employees}
            loading={loadingEmployees}
            getOptionLabel={e => `${e.firstName} ${e.lastName}`}
            onChange={(_, v) => setForm(p => ({ ...p, ownerId: v?.id ?? '' }))}
            fullWidth
            sx={{ width: 214 }}
            renderInput={params => (
              <TextField
                {...params}
                label="Owner"
                required
                fullWidth
                sx={{ width: '100%' }}
                InputProps={{
                  ...params.InputProps,
                  endAdornment: (
                    <>
                      {loadingEmployees ? <CircularProgress size={100} /> : null}
                      {params.InputProps.endAdornment}
                    </>
                  ),
                }}
              />
            )}
          />
        </Grid>
      </Grid>
    </DialogContent>

    <DialogActions>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="contained" disabled={!isValid || loading} onClick={handleSubmit}>
        {loading ? <CircularProgress size={18} /> : 'Create'}
      </Button>
    </DialogActions>
  </Dialog>
)
}