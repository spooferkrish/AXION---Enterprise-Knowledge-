from app.modules.discovery import Resource,register
from .models import IdentityProvider,IdentityAccount
from .schemas import IdentityProviderInput,IdentityAccountInput
register(Resource("identity-providers","Identity providers",IdentityProvider,IdentityProviderInput,"Identity & access",None))
register(Resource("identity-accounts","Identity accounts",IdentityAccount,IdentityAccountInput,"Identity & access",None))
