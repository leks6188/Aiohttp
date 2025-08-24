import json
from sqlalchemy.exc import IntegrityError
from aiohttp import web
from sqlalchemy.ext.asyncio import AsyncSession
from models import Session, Adv, close_orm,init_orm


def get_http_error(err_cls, message: str|dict|list):
    error_msg = json.dumps({"error": message})
    return err_cls(text=error_msg, content_type='application/json')


app = web.Application()

async def orm_context(app:web.Application):
    await init_orm()
    yield
    await close_orm()


@web.middleware
async def session_middleware(request:web.Request,handler):
    async with Session() as session:
        request.session = session
        response = await handler(request)
        return response

app.middlewares.append(session_middleware)
app.cleanup_ctx.append(orm_context)


async def add_adv(adv:Adv,session:AsyncSession):
    session.add(adv)
    try:
        await session.commit()
    except IntegrityError:
        raise get_http_error(web.HTTPConflict, "Adv already exist")

class AdvView(web.View):

    @property
    def adv_id(self):
        return int(self.request.match_info["adv_id"])

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def get_current_adv(self):
        adv = await  self.session.get(Adv,self.adv_id)
        if adv is None:
            raise get_http_error(web.HTTPNotFound,"Advertisement Not Found")
        return adv


    async def get(self):
        adv = await self.get_current_adv()
        return web.json_response(adv.to_dict)


    async def post(self):
        json_data = await self.request.json()
        adv = Adv(header=json_data["header"],
                  owner=json_data["owner"],
                  description=json_data["description"],
                  )
        await add_adv(adv,self.session)
        return web.json_response(adv.to_dict)

    async def delete(self):
        adv = await self.get_current_adv()
        await self.session.delete(adv)
        await self.session.commit()
        return web.json_response({"status":"ok","message":"User deleted"})



app.add_routes([
    web.post("/adv",AdvView),
     web.get("/adv/{adv_id}",AdvView),
    web.delete("/adv/{adv_id}",AdvView),
])


web.run_app(app)
