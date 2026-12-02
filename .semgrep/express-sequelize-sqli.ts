import { type Request, type Response } from 'express'
import * as models from '../models/index'

export function login () {
  return (req: Request, res: Response) => {
    // ruleid: express-sequelize-sqli
    models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email || ''}'`, { plain: true })
  }
}

export function search () {
  return (req: Request, res: Response) => {
    let criteria: any = req.query.q ?? ''
    criteria = criteria.length <= 200 ? criteria : criteria.substring(0, 200)
    // ruleid: express-sequelize-sqli
    models.sequelize.query(`SELECT * FROM Products WHERE name LIKE '%${criteria}%'`)
  }
}

export function safeBind () {
  return (req: Request, res: Response) => {
    // ok: express-sequelize-sqli
    models.sequelize.query('SELECT * FROM Users WHERE email = $email', { bind: { email: req.body.email } })
  }
}

export function safeNumber () {
  return (req: Request, res: Response) => {
    const id = Number(req.params.id)
    // ok: express-sequelize-sqli
    models.sequelize.query(`SELECT * FROM Products WHERE id = ${id}`)
  }
}
