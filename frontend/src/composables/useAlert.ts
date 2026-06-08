import Swal from 'sweetalert2'

// FinanceFlow-themed SweetAlert2
const baseConfig = {
  customClass: {
    confirmButton: 'ff-swal-confirm',
    cancelButton: 'ff-swal-cancel',
    popup: 'ff-swal-popup',
    title: 'ff-swal-title',
  },
  buttonsStyling: false,
}

const Toast = Swal.mixin({
  toast: true,
  position: 'bottom-end',
  showConfirmButton: false,
  timer: 3200,
  timerProgressBar: true,
  customClass: {
    popup: 'ff-toast-popup',
    timerProgressBar: 'ff-toast-progress',
  },
})

export function useAlert() {
  async function confirm(
    title: string,
    text: string,
    opts: { confirmText?: string; danger?: boolean } = {}
  ): Promise<boolean> {
    const result = await Swal.fire({
      ...baseConfig,
      title,
      text,
      icon: opts.danger ? 'warning' : 'question',
      showCancelButton: true,
      confirmButtonText: opts.confirmText ?? 'Confirm',
      cancelButtonText: 'Cancel',
      reverseButtons: true,
      focusCancel: true,
    })
    return result.isConfirmed
  }

  function success(message: string) {
    Toast.fire({ icon: 'success', title: message })
  }

  function error(message: string) {
    Toast.fire({ icon: 'error', title: message })
  }

  function info(message: string) {
    Toast.fire({ icon: 'info', title: message })
  }

  return { confirm, success, error, info }
}
