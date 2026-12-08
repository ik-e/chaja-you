import os,sys
from pathlib import Path
import win32api,win32security,ntsecuritycon
from auth_store import WindowsDPAPI,FileStore,AuthStore
from test_auth_store import NOW
from test_db_binding import BindingTest

class DPAPIBindingTest(BindingTest):
    def setUp(self):
        super().setUp()
        root=Path(self.tmp.name)/'dpapi-private';root.mkdir()
        token=win32security.OpenProcessToken(win32api.GetCurrentProcess(),win32security.TOKEN_QUERY)
        current=win32security.GetTokenInformation(token,win32security.TokenUser)[0]
        system=win32security.CreateWellKnownSid(win32security.WinLocalSystemSid,None)
        admins=win32security.CreateWellKnownSid(win32security.WinBuiltinAdministratorsSid,None)
        dacl=win32security.ACL()
        flags=win32security.OBJECT_INHERIT_ACE|win32security.CONTAINER_INHERIT_ACE
        for sid in (current,system,admins): dacl.AddAccessAllowedAceEx(win32security.ACL_REVISION,flags,ntsecuritycon.FILE_ALL_ACCESS,sid)
        win32security.SetNamedSecurityInfo(str(root),win32security.SE_FILE_OBJECT,win32security.DACL_SECURITY_INFORMATION|win32security.PROTECTED_DACL_SECURITY_INFORMATION,None,None,dacl,None)
        self.cipher=WindowsDPAPI();self.private_root=root
        self.backend=FileStore(root,self.cipher)
        self.s=AuthStore(self.backend,self.current,self.proof,lambda:NOW)
    def test_restart_after_write(self):
        st=self.begin();tag=self.s.save(self.binding,st,{'cookies':[{'name':'fixture_session','value':'SYNTHETIC_ONLY_123','domain':'example.invalid','path':'/'}],'origins':[]})
        self.c.close();self.c=__import__('integrated_probe').connect(self.db)
        self.backend=FileStore(self.private_root,WindowsDPAPI());self.s.backend=self.backend
        self.assertEqual(self.s.exists(self.binding),'UNKNOWN');self.finish(st,tag);self.assertEqual(self.s.load(self.binding),{'cookies':[{'name':'fixture_session','value':'SYNTHETIC_ONLY_123','domain':'example.invalid','path':'/'}],'origins':[]})
    def test_actual_dpapi_file_acl_excludes_unrelated_principals(self):
        st=self.begin();self.s.save(self.binding,st,{'cookies':[{'name':'fixture_session','value':'SYNTHETIC_ONLY_123','domain':'example.invalid','path':'/'}],'origins':[]})
        path=self.backend._path(self.binding.slot);sd=win32security.GetNamedSecurityInfo(str(path),win32security.SE_FILE_OBJECT,win32security.DACL_SECURITY_INFORMATION);acl=sd.GetSecurityDescriptorDacl()
        allowed={win32security.ConvertSidToStringSid(acl.GetAce(i)[2]) for i in range(acl.GetAceCount()) if acl.GetAce(i)[0][0]==win32security.ACCESS_ALLOWED_ACE_TYPE}
        current=win32security.GetTokenInformation(win32security.OpenProcessToken(win32api.GetCurrentProcess(),win32security.TOKEN_QUERY),win32security.TokenUser)[0]
        current_sid=win32security.ConvertSidToStringSid(current)
        system_sid=win32security.ConvertSidToStringSid(win32security.CreateWellKnownSid(win32security.WinLocalSystemSid,None))
        admin_sid=win32security.ConvertSidToStringSid(win32security.CreateWellKnownSid(win32security.WinBuiltinAdministratorsSid,None))
        owner_rights=win32security.ConvertSidToStringSid(win32security.CreateWellKnownSid(win32security.WinCreatorOwnerRightsSid,None))
        owner=win32security.GetNamedSecurityInfo(str(path),win32security.SE_FILE_OBJECT,win32security.OWNER_SECURITY_INFORMATION).GetSecurityDescriptorOwner()
        self.assertEqual(win32security.ConvertSidToStringSid(owner),current_sid)
        self.assertIn(allowed,({current_sid,system_sid,admin_sid},{owner_rights,system_sid,admin_sid}))

if __name__=='__main__':
 import unittest
 unittest.main(verbosity=2)
