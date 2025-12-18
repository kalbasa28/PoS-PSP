import { useEffect, useMemo, useState, useCallback } from 'react'
import {
  Box,
  Typography,
  Button,
  Paper,
  CircularProgress,
  Card,
  CardContent,
  Grid,
  Divider,
  Tooltip,
  Stack,
  IconButton,
  Alert,
} from '@mui/material'
import EditIcon from '@mui/icons-material/Edit'
import BusinessIcon from '@mui/icons-material/Business'
import RefreshIcon from '@mui/icons-material/Refresh'
import { getOrderReservationManagementSystemAPI } from '../api/generated'
import type { BusinessInfo } from '../api/generated'
import EditBusinessDialog from '../components/businesses/EditBusinessDialog'
import { useAuth } from '../context/AuthContext'

export default function BusinessOwnerPage() {
  const api = useMemo(() => getOrderReservationManagementSystemAPI(), [])
  const { employee } = useAuth()

  const [business, setBusiness] = useState<BusinessInfo | null>(null)
  const [editOpen, setEditOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const isOwner = employee?.role === 'owner'

  const load = useCallback(async () => {
    const businessId =
      (employee as any)?.businessId ?? (employee as any)?.business_id ?? null

    if (!businessId) {
      setBusiness(null)
      setError(null)
      return
    }

    try {
      setLoading(true)
      setError(null)

      const resp = await api.listBusinesses({
        limit: 100,
        offset: 0,
        sortBy: 'name',
        sortOrder: 'asc',
      })

      const items = resp.data.items ?? []
      const mine = items.find(b => b.id === businessId) ?? null //  quick fix for presentation

      setBusiness(mine)
    } catch (e: any) {
      setError(e?.message ?? 'Failed to load business information')
      setBusiness(null)
    } finally {
      setLoading(false)
    }
  }, [api, employee])

  useEffect(() => {
    load()
  }, [load])

  if (loading) {
    return (
      <Box sx={{ p: 4, display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 'calc(100vh - 64px)' }}>
        <CircularProgress size={40} />
        <Typography sx={{ ml: 3, color: 'text.secondary' }}>Loading your business information...</Typography>
      </Box>
    )
  }

  return (
    <Box sx={{ p: 3 }}>
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {!business ? (
        <Paper sx={{ p: 6, textAlign: 'center', maxWidth: 600, mx: 'auto', mt: 4 }}>
          <BusinessIcon sx={{ fontSize: 60, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" gutterBottom>
            No Business Found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Your account is not currently associated with any business (or it wasn’t found in the list).
          </Typography>

          <Box sx={{ mt: 2 }}>
            <Button startIcon={<RefreshIcon />} variant="outlined" onClick={load}>
              Retry
            </Button>
          </Box>
        </Paper>
      ) : (
        <Grid container spacing={3}>
          <Grid size={{ xs: 12 }}>
            <Card elevation={2}>
              <CardContent sx={{ p: 4 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                    <BusinessIcon fontSize="large" color="primary" />
                    <Typography variant="h4" fontWeight={700}>
                      {business.name}
                    </Typography>
                  </Box>
                  <Stack direction="row" spacing={1}>
                    <IconButton onClick={load} size="small">
                      <RefreshIcon />
                    </IconButton>
                    {isOwner && (
                      <Button
                        size="small"
                        startIcon={<EditIcon />}
                        onClick={() => setEditOpen(true)}
                        variant="outlined"
                      >
                        Edit
                      </Button>
                    )}
                  </Stack>
                </Box>

                <Divider sx={{ mb: 4 }} />

                <Grid container spacing={4}>
                  <Grid size={{ xs: 12, md: 4 }}>
                    <Stack spacing={3}>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Email</Typography>
                        <Typography>{business.email}</Typography>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Phone</Typography>
                        <Typography>{business.phoneNumber}</Typography>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Website</Typography>
                        <Tooltip title={business.website ? 'Visit website' : ''} disableHoverListener={!business.website}>
                          <Typography
                            color={business.website ? 'primary' : 'text.secondary'}
                            sx={{
                              cursor: business.website ? 'pointer' : 'default',
                              '&:hover': business.website ? { textDecoration: 'underline' } : undefined,
                            }}
                            onClick={() => {
                              if (!business.website) return
                              window.open(
                                business.website.startsWith('http') ? business.website : `https://${business.website}`,
                                '_blank'
                              )
                            }}
                          >
                            {business.website || '-'}
                          </Typography>
                        </Tooltip>
                      </Box>
                    </Stack>
                  </Grid>

                  <Grid size={{ xs: 12, md: 4 }}>
                    <Stack spacing={3}>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Address</Typography>
                        <Typography>{business.address}</Typography>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Postal Code</Typography>
                        <Typography>{business.postalCode || '-'}</Typography>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Country</Typography>
                        <Typography>{business.country}</Typography>
                      </Box>
                    </Stack>
                  </Grid>

                  <Grid size={{ xs: 12, md: 4 }}>
                    <Stack spacing={3}>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">Company Code</Typography>
                        <Typography fontFamily="monospace" fontWeight={500}>
                          {business.companyCode}
                        </Typography>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">VAT Code</Typography>
                        <Typography fontFamily="monospace">{business.vatCode || '-'}</Typography>
                      </Box>
                    </Stack>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {business && editOpen && isOwner && (
        <EditBusinessDialog
          open
          business={business}
          onClose={() => setEditOpen(false)}
          onUpdated={load}
        />
      )}
    </Box>
  )
}
