#include "stdafx.h"
#include "afxdialogex.h"
#include "chitai_na.h"
#include "chitai_naAbout.h"
#include "version.h"

CAboutDlg::CAboutDlg() : CDialogEx(CAboutDlg::IDD)
{
}

BOOL CAboutDlg::OnInitDialog()
{
	/* вызваем базовый метод первым */
	CDialogEx::OnInitDialog();

	CString version;
	version.Format(L"Version %s\n", _T(FILE_VERSIONSTRING));
	m_sta_version_.SetWindowText(version);

	CString license;
	license.LoadString(IDS_LICENSE);
	m_edt_license_.SetWindowText(license);

	return TRUE;
}

void CAboutDlg::DoDataExchange(CDataExchange* pDX)
{
	CDialogEx::DoDataExchange(pDX);
	DDX_Control(pDX, IDC_EDIT, m_edt_license_);
	DDX_Control(pDX, IDC_STATIC_VERSION, m_sta_version_);
}

BEGIN_MESSAGE_MAP(CAboutDlg, CDialogEx)
END_MESSAGE_MAP()