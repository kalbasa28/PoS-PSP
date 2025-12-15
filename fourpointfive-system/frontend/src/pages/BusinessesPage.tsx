import { useEffect, useMemo, useState } from 'react'
import {
  Box,
  Typography,
  TextField,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  CircularProgress,
  Alert,
  TableSortLabel,
  IconButton,
  Tooltip
} from '@mui/material'
import EditIcon from '@mui/icons-material/Edit'

import { getOrderReservationManagementSystemAPI } from '../api/generated'
import type { BusinessInfo } from '../api/generated'

import CreateBusinessDialog from '../components/businesses/CreateBusinessDialog'
import EditBusinessDialog from '../components/businesses/EditBusinessDialog'

type SortField = 'name' | 'country'
type SortOrder = 'asc' | 'desc'

type Meta = {
  limit: number
  offset: number
  total: number
  returned: number
}

export default function BusinessesPage() {
  const api = useMemo(() => getOrderReservationManagementSystemAPI(), [])

  const [nameInput, setNameInput] = useState('')
  const [countryInput, setCountryInput] = useState('')
  const [name, setName] = useState('')
  const [country, setCountry] = useState('')

  const [sortBy, setSortBy] = useState<SortField>('name')
  const [sortOrder, setSortOrder] = useState<SortOrder>('asc')

  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(20)

  const [items, setItems] = useState<BusinessInfo[]>([])
  const [meta, setMeta] = useState<Meta>({
    limit: 20,
    offset: 0,
    total: 0,
    returned: 0,
  })

  const [createOpen, setCreateOpen] = useState(false)
  const [editBusiness, setEditBusiness] = useState<BusinessInfo | null>(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const offset = page * rowsPerPage

  const loadBusinesses = async () => {
    try {
      setLoading(true)
      setError(null)

      const resp = await api.listBusinesses({
        limit: rowsPerPage,
        offset,
        name: name || undefined,
        country: country || undefined,
        sortBy,
        sortOrder,
      })

      setItems(resp.data.items ?? [])
      setMeta(resp.data.meta as Meta)
    } catch (e: any) {
      setError(e?.message ?? 'Failed to load businesses')
      setItems([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadBusinesses()
  }, [name, country, sortBy, sortOrder, page, rowsPerPage])

  const handleSearch = () => {
    setPage(0)
    setName(nameInput.trim())
    setCountry(countryInput.trim())
  }

  const handleClear = () => {
    setNameInput('')
    setCountryInput('')
    setName('')
    setCountry('')
    setPage(0)
  }

  const handleRequestSort = (field: SortField) => {
    setPage(0)
    if (sortBy === field) {
      setSortOrder(o => (o === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortBy(field)
      setSortOrder('asc')
    }
  }

  const headCell = (label: string, field: SortField) => (
    <TableCell sx={{ fontWeight: 700 }}>
      <TableSortLabel
        active={sortBy === field}
        direction={sortBy === field ? sortOrder : 'asc'}
        onClick={() => handleRequestSort(field)}
      >
        {label}
      </TableSortLabel>
    </TableCell>
  )

  const staticCell = (label: string) => (
    <TableCell sx={{ fontWeight: 700 }}>{label}</TableCell>
  )

  return (
    <Box sx={{ p: 3, display: 'flex', flexDirection: 'column', gap: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
        <Typography variant="h5" fontWeight={700}>
          Businesses
        </Typography>
        <Button variant="contained" onClick={() => setCreateOpen(true)}>
          Create Business
        </Button>
      </Box>

      <Paper sx={{ p: 2, display: 'flex', gap: 2 }}>
        <TextField
          label="Business Name"
          size="small"
          value={nameInput}
          onChange={e => setNameInput(e.target.value)}
        />
        <TextField
          label="Country"
          size="small"
          value={countryInput}
          onChange={e => setCountryInput(e.target.value)}
        />
        <Button variant="contained" onClick={handleSearch}>
          Search
        </Button>
        <Button variant="outlined" onClick={handleClear}>
          Clear
        </Button>
      </Paper>

      {error && <Alert severity="error">{error}</Alert>}

      <Paper>
        <TableContainer sx={{ maxHeight: 520 }}>
          <Table stickyHeader size="small">
            <TableHead>
              <TableRow>
                {headCell('Name', 'name')}
                {staticCell('Address')}
                {headCell('Country', 'country')}
                {staticCell('Email')}
                {staticCell('Phone')}
                {staticCell('Company Code')}
                {staticCell('Postal Code')}
                {staticCell('VAT')}
                {staticCell('Website')}
                {staticCell('Owner')}
                {staticCell('Actions')}
              </TableRow>
            </TableHead>

            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={11} align="center">
                    <CircularProgress />
                  </TableCell>
                </TableRow>
              ) : items.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={11} align="center">
                    No businesses found
                  </TableCell>
                </TableRow>
              ) : (
                items.map(b => (
                  <TableRow key={b.id} hover>
                    <TableCell>{b.name}</TableCell>
                    <TableCell>{b.address}</TableCell>
                    <TableCell>{b.country}</TableCell>
                    <TableCell>{b.email}</TableCell>
                    <TableCell>{b.phoneNumber}</TableCell>
                    <TableCell>{b.companyCode}</TableCell>
                    <TableCell>{b.postalCode ?? '-'}</TableCell>
                    <TableCell>{b.vatCode ?? '-'}</TableCell>
                    <TableCell>{b.website ?? '-'}</TableCell>
                    <TableCell>{b.ownerId.slice(0, 8)}…</TableCell>
                    <TableCell>
                      <Tooltip title="Edit business">
                        <IconButton
                          size="small"
                          onClick={() => setEditBusiness(b)}
                          aria-label="edit"
                        >
                          <EditIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>

        <TablePagination
          component="div"
          count={meta.total}
          page={page}
          onPageChange={(_, p) => setPage(p)}
          rowsPerPage={rowsPerPage}
          onRowsPerPageChange={e => {
            setRowsPerPage(Number(e.target.value))
            setPage(0)
          }}
        />
      </Paper>

      <CreateBusinessDialog
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        onCreated={loadBusinesses}
      />

      {editBusiness && (
        <EditBusinessDialog
          open
          business={editBusiness}
          onClose={() => setEditBusiness(null)}
          onUpdated={loadBusinesses}
        />
      )}
    </Box>
  )
}
